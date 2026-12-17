#!/usr/bin/env python3
"""Local-only IDEmu review. No vehicle address or network deployment is accepted."""
import argparse, hashlib, json, os, shutil, socket, stat, struct, subprocess, sys, time
from pathlib import Path
from urllib.request import Request, urlopen

REPO = Path(__file__).resolve().parents[1]
EID = "f20-baitermin"
PORT = 8769
FILES = ("boot.ifs", "sda.img", "sdb.img", "shim.img")

def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""): h.update(chunk)
    return h.hexdigest()

def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")

def api(route, data=None):
    req = Request("http://127.0.0.1:%d%s" % (PORT, route),
                  data=None if data is None else json.dumps(data).encode(),
                  headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=40) as r:
        raw = r.read()
        return raw if route.endswith(".png") else json.loads(raw)

def verify_lab(lab):
    c = json.loads((lab / "lab.json").read_text())
    if c["schema"] != 1 or c["id"] != EID or Path(c["lab"]).resolve() != lab:
        raise ValueError("Not an initialized Baitermin emulator lab")
    idemu = Path(c["idemu"]).resolve()
    env = lab / EID
    if (idemu / "environments" / EID).resolve() != env:
        raise ValueError("Environment link differs")
    for name, sha in c["baseline_hashes"].items():
        if digest(lab / "baseline" / name) != sha: raise ValueError("Baseline changed: " + name)
    return c, idemu, env

def server_process(lab):
    p = lab / "server.json"
    if not p.exists(): return None
    r = json.loads(p.read_text())
    proc = Path("/proc") / str(r["pid"])
    if not proc.exists(): return None
    args = (proc / "cmdline").read_bytes()
    marker = b"BAITERMIN_LAB_ROOT=" + str(lab).encode() + b"\0"
    if (proc / "stat").read_text().split()[21] != r["start"] or marker not in (proc / "environ").read_bytes():
        raise ValueError("Server PID identity mismatch")
    if b"xvfb-run" not in args: raise ValueError("Unexpected server process")
    return r

def stopped(lab):
    if server_process(lab):
        s = api("/api/run/status")
        if s.get("state") not in ("stopped", "idle"): raise ValueError("Stop this lab before changing images")

def init(lab, idemu, baseline):
    if (lab / "lab.json").exists(): raise ValueError("Already initialized")
    if not (idemu / "idemu/runtime.py").is_file(): raise ValueError("IDEmu checkout missing")
    if (idemu / "environments" / EID).exists(): raise ValueError("Environment ID already exists")
    if baseline.resolve() == (lab / EID).resolve(): raise ValueError("Baseline must be separate")
    for n in FILES:
        if not (baseline / "images" / n).is_file(): raise ValueError("Incomplete baseline")
    lab.mkdir(parents=True, exist_ok=True)
    b = lab / "baseline"; b.mkdir()
    e = lab / EID; (e / "images").mkdir(parents=True)
    hashes = {}
    for n in FILES:
        shutil.copyfile(baseline / "images" / n, b / n)
        hashes[n] = digest(b / n)
        shutil.copyfile(b / n, e / "images" / n)
    shutil.copyfile(baseline / "env.json", b / "env.json")
    hashes["env.json"] = digest(b / "env.json")
    cfg = json.loads((b / "env.json").read_text())
    cfg.update(id=EID, name="Baitermin local MTools review", fast_boot=False)
    cfg.pop("native_plugin_store", None)
    cfg["net"] = dict(ssh_port=2227, can_port=29578, gps_port=29579)
    cfg["variants"] = {"0x01a0": 1}
    cfg["coding"].setdefault("extra", {}).update(REMOTE_HMI=1, A4A=1, A4A_REMOTE_APPS=1)
    save(e / "env.json", cfg)
    if (baseline / "build.json").exists(): shutil.copyfile(baseline / "build.json", e / "build.json")
    (idemu / "environments" / EID).symlink_to(e, target_is_directory=True)
    (lab / "results").mkdir(exist_ok=True)
    save(lab / "lab.json", dict(schema=1, id=EID, lab=str(lab), idemu=str(idemu),
                               baseline_hashes=hashes, source_commit=subprocess.check_output(
                                   ["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()))
    print("Initialized independent images and checksummed recovery copy")

def stage(lab, install):
    c, idemu, e = verify_lab(lab); stopped(lab)
    sys.path.insert(0, str(idemu))
    from idemu import codegen
    from idemu.qnxfs import qnx4, mkdisk
    # Always validate the complete reviewed catalogue before staging the one selected app.
    if install:
        subprocess.run([sys.executable, "-B", "tools/baitermin_resources.py", str(lab/"inputs-v2")],
                       cwd=REPO/"source", check=True)
        subprocess.run([sys.executable, "-B", "tools/stage_payload.py", "--check"], cwd=REPO/"source", check=True)
    def tree(path):
        reader = qnx4.R(str(path)); result = mkdisk.Tree()
        for p, ent in reader.walk():
            if p in ("/.bitmap", "/.inodes", "/.boot", "/.altboot"): continue
            if stat.S_ISDIR(ent["mode"]): result.mkdir(p, ent["mode"])
            else: result.add(p, ent["mode"], lambda ent=ent: reader.read(ent), ent["size"], ent["mtime"])
        return reader, result
    def add(t, p, data, mode=0o100644): t.add(p, mode, data, len(data))
    r, t = tree(lab/"baseline/sda.img")
    entries = dict(r.walk())
    profile = json.loads((REPO/"source/installer-profiles.json").read_text())["NBTevo_Y24073J"]
    for key, name in (("app","libAppFramework.A.so"),("core","libCoreFramework.A.so")):
        actual = hashlib.sha256(r.read(entries["/repository/istep/opt/hmi/ID5/lib/"+name])).hexdigest()
        if actual != profile[key]: raise ValueError("Framework hash gate failed: "+key)
    # Preserve any existing plugin content in the baseline. Refuse collisions.
    if any("/Plugins/MTools/" in p or p.startswith("/baitermin-plugins/") for p in entries):
        raise ValueError("Baseline already has a conflicting plugin")
    t.mkdir("/baitermin-plugins")
    payload = {}
    if install:
        for p in sorted((REPO/"source/payload/MTools").iterdir()):
            if not p.is_file() or p.is_symlink(): raise ValueError("Unexpected payload entry")
            data = p.read_bytes(); payload[p.name] = hashlib.sha256(data).hexdigest()
            add(t, "/baitermin-plugins/MTools/"+p.name, data, 0o100755 if data.startswith(b"\x7fELF") else 0o100644)
    hist=lab/"history"/str(time.time_ns());hist.mkdir(parents=True)
    for n in ("sda.img","shim.img"): shutil.copyfile(e/"images"/n, hist/n)
    mkdisk.write(t, str(e/"images/sda.new"), (lab/"baseline/sda.img").stat().st_size//512)
    r.f.close()
    r,t=tree(lab/"baseline/shim.img")
    boot=r.read(dict(r.walk())["/boot.sh"])
    for p in ("/var/opt/hmi/data/ID5", "/var/opt/hmi/data/rw", "/var/opt/sys", "/var/dump"): t.mkdir(p)
    overlay="\n".join(["# Isolated Baitermin lab; no physical network",
        "ln -sfP /fs/shim/var /var",
        "ln -sP /fs/sda0/baitermin-plugins /var/opt/hmi/data/ID5/Plugins",
        "ln -sP /fs/sda0/baitermin-plugins /opt/hmi/ID5/data/ro/Plugins",""])
    if boot.count(b"export SYSNAME=")!=1: raise ValueError("Unsupported boot layout")
    add(t,"/boot.sh",boot.replace(b"export SYSNAME=",overlay.encode()+b"export SYSNAME="),0o100755)
    cfg=json.loads((e/"env.json").read_text())
    cfg["coding"].setdefault("extra", {}).update(REMOTE_HMI=1, A4A=1, A4A_REMOTE_APPS=1)
    cfg["variants"]={"0x01a0":1}
    table,_,warnings=codegen.build_table(codegen.profile_for(cfg))
    if warnings: raise ValueError(warnings)
    add(t,"/coding.tab",table)
    add(t,"/variants.bin",struct.pack("<I",0x800001a0))
    mkdisk.write(t,str(e/"images/shim.new"),30720);r.f.close()
    os.replace(e/"images/sda.new",e/"images/sda.img")
    os.replace(e/"images/shim.new",e/"images/shim.img")
    save(e/"env.json",cfg)
    save(lab/"staged.json",dict(app="MTools" if install else None,files=payload,
        images={n:digest(e/"images"/n) for n in ("sda.img","shim.img")}))
    print("Staged", "MTools only" if install else "plugin-free recovery")

def start(lab):
    c,idemu,e=verify_lab(lab)
    if not server_process(lab):
        with socket.socket() as sock:
            if sock.connect_ex(("127.0.0.1",PORT))==0: raise ValueError("Port occupied by an unowned server")
        env=dict(os.environ,LIBGL_ALWAYS_SOFTWARE="1",IDEMU_NO_SNAPSHOT="1",
                 PYTHONDONTWRITEBYTECODE="1",IDEMU_QEMU_EXTRA="-nic none",BAITERMIN_LAB_ROOT=str(lab))
        with open(lab/"server.log","ab") as log:
            proc=subprocess.Popen(["xvfb-run","-a","python3","-B","-m","idemu","gui",
                "--port",str(PORT),"--no-browser"],cwd=idemu,env=env,stdout=log,stderr=log,start_new_session=True)
        save(lab/"server.json",dict(pid=proc.pid,start=Path("/proc",str(proc.pid),"stat").read_text().split()[21]))
        for _ in range(60):
            try: api("/api/run/status");break
            except OSError: time.sleep(.25)
        else: raise RuntimeError("Server failed to start")
    stopped(lab)
    print(api("/api/env/"+EID+"/start",{"cold":True}))

def owned_running(lab):
    c,idemu,e=verify_lab(lab)
    if not server_process(lab): raise ValueError("Owned server is not running")
    matches=[]
    for p in Path("/proc").iterdir():
        if not p.name.isdigit():continue
        try: args=(p/"cmdline").read_bytes().split(b"\0")
        except OSError:continue
        if args and b"qemu-system-arm" in args[0] and any(
            x.startswith(b"loader,file=") and Path(os.fsdecode(x.split(b",")[1][5:])).resolve().parent == e/"images"
            for x in args):
            if not any(args[i:i+2]==[b"-nic",b"none"] for i in range(len(args)-1)):
                raise ValueError("Guest network isolation missing")
            matches.append(p)
    if len(matches)!=1:raise ValueError("Exactly one isolated lab QEMU is required")
    return e

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["init","deploy","remove","start","stop","status","capture","test","restore"])
    p.add_argument("--lab",required=True,type=Path)
    p.add_argument("--idemu",type=Path);p.add_argument("--baseline",type=Path)
    p.add_argument("--name",default="screen")
    a=p.parse_args();lab=a.lab.resolve()
    if lab.is_relative_to(REPO): raise ValueError("Keep private emulator data outside Git")
    if a.action=="init":
        if not a.idemu or not a.baseline:p.error("init requires --idemu and --baseline")
        init(lab,a.idemu.resolve(),a.baseline.resolve())
    elif a.action in ("deploy","remove"):stage(lab,a.action=="deploy")
    elif a.action=="start":start(lab)
    elif a.action=="status":
        verify_lab(lab)
        print(api("/api/run/status") if server_process(lab) else {"state":"server stopped"})
    elif a.action=="stop":
        owned_running(lab);print(api("/api/env/"+EID+"/stop",{}))
    elif a.action=="capture":
        owned_running(lab)
        if not a.name.replace("-","").replace("_","").isalnum():raise ValueError("Invalid capture name")
        (lab/"results"/(a.name+".png")).write_bytes(api("/api/run/screen.png"))
    elif a.action=="test":
        e=owned_running(lab)
        cfg=e/"ssh/ssh_config"
        fields=dict(line.strip().split(None,1) for line in cfg.read_text().splitlines() if len(line.strip().split(None,1))==2)
        if fields.get("HostName")!="127.0.0.1" or fields.get("Port")!="2227":
            raise ValueError("SSH target is not the initialized loopback bridge")
        result=subprocess.run(["ssh","-F",str(cfg),"idemu",
            "uname -a; ifconfig -a; ls /var/opt/hmi/data/ID5/Plugins; ls /dev/screen"],
            capture_output=True,timeout=30)
        (lab/"results/probe.txt").write_bytes(result.stdout+result.stderr)
        (lab/"results/probe-screen.png").write_bytes(api("/api/run/screen.png"))
        text=result.stdout.decode(errors="replace")
        report=dict(status=api("/api/run/status"),qnx_arm="QNX" in text and "armle" in text,
                    screen_node_missing="No such file or directory (/dev/screen)" in text,
                    note="This probe does not certify full-screen rendering or controller behaviour.")
        save(lab/"results/probe.json",report)
        print(json.dumps(report,indent=2))
        if not report["qnx_arm"] or report["screen_node_missing"]:sys.exit(2)
    elif a.action=="restore":
        c,_,e=verify_lab(lab);stopped(lab)
        hist=lab/"history"/str(time.time_ns());hist.mkdir(parents=True)
        for n in FILES:
            shutil.copyfile(e/"images"/n,hist/n)
            shutil.copyfile(lab/"baseline"/n,e/"images"/n)
        shutil.copyfile(e/"env.json",hist/"env.json")
        cfg=json.loads((lab/"baseline/env.json").read_text())
        cfg.update(id=EID,name="Baitermin restored Phase 2A baseline",fast_boot=False)
        cfg["net"]=dict(ssh_port=2227,can_port=29578,gps_port=29579)
        save(e/"env.json",cfg)
        if (lab/"staged.json").exists():shutil.copyfile(lab/"staged.json",hist/"staged.json")
        save(lab/"staged.json",dict(app=None,mode="baseline-restored",
             images={n:digest(e/"images"/n) for n in FILES}))
        print("Restored baseline images and configuration; dedicated lab ID and ports retained")
if __name__=="__main__":main()
