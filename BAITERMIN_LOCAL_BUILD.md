# Baitermin ID6 local build and IDEmu review

Use an isolated Windows x64 development machine. The working example uses Ubuntu 24.04 under WSL2. No car, ENET adapter, vehicle Wi-Fi or connection to a head unit is needed. The emulator image, BIOS/OS, BMW assets, commercial fonts and SDK must be licensed to you. Keep them outside Git. This is a local review build. [Cloud findings and known failures](BAITERMIN_VALIDATION.md) apply before any target evaluation.

## 1. Prepare Windows and WSL2

In an elevated PowerShell, if WSL is missing, run the following and restart when prompted.

```powershell
wsl --install -d Ubuntu-24.04
wsl --list --verbose
```

Check that the Ubuntu entry is version 2. Install Microsoft Edge WebView2 Runtime on Windows for the desktop UI. Install your authorised IDEmu version and a compatible NBT Evo ID6 image independently. Record their versions and make a powered-off snapshot before adding files. The repository has no IDEmu distribution, automation interface or universal guest image.

Use Bash inside Ubuntu for the remaining commands unless stated. Keep the checkout on the Linux filesystem for case sensitivity, symlinks and LF line endings. Use a fresh directory, with space for several copies of the payload.

```bash
sudo apt-get update
sudo apt-get install -y build-essential git gh ca-certificates curl unzip python3-venv \
  python3-dev zlib1g-dev fonts-liberation2 fonts-dejavu-core nodejs file
export LAB="$HOME/id6-review"
mkdir -p "$LAB/v2" "$LAB/results"
cd "$LAB"
git -c core.autocrlf=false clone --branch ember/design-system \
  https://github.com/Baitermin/Custom-ID6-Apps.git repo
cd repo
git config core.autocrlf false
git status --short --branch
git rev-parse HEAD | tee "$LAB/results/commit.txt"
git cat-file -e f13636246799e43c9ec53953ffeb14e5504ccb13^{commit}
python3 -m venv "$LAB/venv"
source "$LAB/venv/bin/activate"
python -m pip install Pillow==13.0.0 cryptography==50.0.0 pyelftools capstone
python -c 'import PIL,zlib,cryptography;print(PIL.__version__,zlib.ZLIB_RUNTIME_VERSION,cryptography.__version__)'
cd source
```

Use Go 1.27.3 or later as specified by go.mod. For the cloud version on **Linux amd64**, verify the official Go archive before extracting to a fresh directory.

```bash
cd "$LAB"
curl -fsSLo go.json 'https://go.dev/dl/?mode=json&include=all'
pkg=go1.27.5.linux-amd64.tar.gz
curl -fsSLo "$pkg" "https://go.dev/dl/$pkg"
python - "$pkg" <<'PY' | sha256sum --check - && tar -xzf "$pkg"
import json,sys
print(next(f["sha256"] for v in json.load(open("go.json")) for f in v["files"]
           if f["filename"] == sys.argv[1]), sys.argv[1])
PY
export PATH="$LAB/go/bin:$PATH"
go version
cd "$LAB/repo/source"
```

Cloud used Python 3.12.14 and zlib 1.3.2. Different compression libraries can change archive hashes. Use the committed PNGs first. Only the optional redraw needs host typography. Legacy comparisons use licensed Arial regular, Bold, Narrow Bold and some legacy art uses Arial Black. Verify locally installed files. Arial Narrow may need a separately licensed installation.

```bash
export ID6_FONT_DIR=/mnt/c/Windows/Fonts
for font in arial.ttf arialbd.ttf ARIALNB.TTF ariblk.ttf; do
  test -r "$ID6_FONT_DIR/$font" || echo "Missing $font"
done
```

The override applies to system_fonts.py. The older add_still_previews.py hardcodes a Windows path. Do not run that global script here. Do not rename substitute fonts to Arial. The optional Baitermin redraw used Liberation Sans Bold in Linux without an Arial override.

## 2. Reproduce the ten apps with unchanged binaries

Use the signed public **CalgonDD v2.0.0** input only. GitHub CLI may require `gh auth login` for the public download. Keep the three original files unchanged. Never use your own signing key to represent a CalgonDD download.

```bash
cd "$LAB/repo/source"
gh release download v2.0.0 --repo CalgonDD/Custom-ID6-Apps \
  --pattern 'ID6-App-Files.*' --dir "$LAB/v2"
sha256sum "$LAB"/v2/* > "$LAB/results/inputs.sha256"
python -B tools/baitermin_resources.py "$LAB/v2" --write --reuse-binaries
python -B tools/baitermin_resources.py "$LAB/v2"
git diff --stat
git diff --exit-code -- baitermin_artwork.json native/plugin
```

Stop on failure or unexpected tracked changes. Use a fresh checkout for each build. The write command recreates ignored image archives and replaces generated art only when it matches the receipt. It refuses differing native outputs and private plugin overrides. The second pass rebuilds in a temporary directory and compares bytes. Check platform differences against the reviewed receipt before accepting anything. Keep the Git history containing the baseline. A source ZIP cannot supply it.

The installer catalogue requires all 15 entries for staging. Only the ten individual apps receive artwork, including seven alternate MStrobe vehicle pictures. All other image archives pass through from signed inputs and other packs stay at public Git baseline. Select only your ten in an authorised offline test. M Apps conflicts with its five standalone members. The 35 ARM files are ignored local inputs. Do not add them, payload, archives, framework copies or installers to Git.

For a deliberate **redraw only**, use a separate checkout. The following rebuilds the marks, static hover artwork and concepts, then the ten standalone apps. Recheck every diff. Do not use global M Apps or private-logo generators.

```bash
python -B tools/baitermin_brand.py
GOBIN="$LAB/bin" go install github.com/tc-hib/go-winres@v0.3.3
"$LAB/bin/go-winres" make --arch amd64
env -u ID6_FONT_DIR python -B native/tools/make_ember_hover.py
env -u ID6_FONT_DIR python -B native/tools/preview_ember.py
python -B tools/baitermin_resources.py "$LAB/v2" --write --refresh-artwork
python -B tools/build_v2_demo.py
```

## 3. Verify and stage

Run each check separately and save failures. Never continue to target evaluation with unresolved safety or resource checks. The resource workflow already generates the public map. The explicit check below also writes offline comparison pictures outside the checkout.

```bash
cd "$LAB/repo/source"
python -B native/tools/set_list_order.py --check
python -B native/tests/test_plugin_xml.py
ID6_PUBLIC=1 python -B native/tools/make_accent_maps.py --check --preview "$LAB/results/bronze" E5A365
python -B tools/stage_payload.py
python -B tools/stage_payload.py --check
python -B -m unittest discover -s tools
node --check web/app.js
for f in tools/test*.js; do node "$f" || break; done
ID6_VERIFY_BAITERMIN=1 go test -race -timeout 40m ./...
go vet ./...
cd native
make -j1 build/dash-screen build/mshift-screen
python -B tools/baitermin_frames.py
python -B tools/baitermin_originals.py
python -B mtools/tests/test_header_masks.py
sh mtools/tests/public_art.sh
make -j1 test-hmi
make -j1 test
python -B tests/test_mtools_accent_pages.py
```

Run worker suites serially because they share a diagnostic lease. The native Makefile stops on the first failure. Run remaining commands from its test recipe individually and record all results. The public art budget test also checks the unchanged MHDLive entry in the shared map and currently exits nonzero. No production map is written by the header experiment.

For additional factory and recovery tests, supply the authorised 14 flat factory files listed in native/mtools/src/accent_core.h, matching Test G blue 0066FF reference files, and the optional stock read-only tree for 15 extra assets. Do not synthesise these inputs. Use only disposable test directories. From source/native with those private paths available under the example directory, run the following.

```bash
export PRIVATE=/opt/id6-private
F="$PRIVATE/accent_test/factory/id6l_widgetasset"
G="$PRIVATE/accent_test/emulator_results_2026-12-07/test_G_one_colour/files_blue_0066FF"
cc -O2 mtools/tests/test_accent_core.c -lz -lm -o build/test_accent_core
cc -O2 -DACCENT_HOST_TEST -Imtools/include -Imtools/src -Isrc mtools/src/accent_tool.c -lz -lm -o build/accent-host
build/test_accent_core "$F" "$G"
python -I mtools/tests/test_accent_tool.py "$PWD/build/accent-host" "$F" "$G" "$(mktemp -d)" "$PRIVATE/stock-ro"
python -I mtools/tests/test_accent_apps.py "$PWD/build/accent-host" "$F" "$(mktemp -d)"
```

The [offline V2 study](docs/v2/Baitermin-ID6-V2.html) opens directly in a modern Windows browser. For automated UI checks from source, install Playwright in the venv and use Linux Chromium under WSL. The script starts a temporary loopback HTTP server, captures the V2 pages and checks an installer UI with stubbed bootstrap data. Use a public-only working tree without private inputs.

```bash
cd "$LAB/repo/source"
python -m pip install playwright
python -m playwright install --with-deps chromium
python -B tools/build_v2_demo.py
python -B tools/v2_review.py
```

## 4. Optional QNX source build in a separate tree

Skip this section for resource reuse. Use licensed QNX SDP 6.5 Linux x86 host tools with the GCC 4.4.2 ARMv7 little-endian C and G++ variants. The old 32-bit host tools must work with your installed compatibility libraries and licence manager. If unsupported in WSL2 use an approved Linux SDK VM. Windows qcc.exe cannot be substituted in these Bash commands. Verify the licence and toolchain with the SDK vendor if a check fails.

Supply authorised matching NBT Evo reference frameworks libAppFramework.A.so and libCoreFramework.A.so plus runtime link inputs libm.so.2, libsocket.so.3 and libstdc++.so.6. Use your actual private paths. None is supplied by the release download. Keep the SDK and licence files outside the repository.

```bash
cd "$LAB/repo"
git worktree add --detach "$LAB/qnx-review" HEAD
cd "$LAB/qnx-review/source/native"
export QNX_HOST=/opt/qnx650/host/linux/x86 QNX_TARGET=/opt/qnx650/target/qnx6
export QNX_CONFIGURATION=/etc/qnx
export NBTEVO_FRAMEWORKS_DIR=/opt/id6-private/frameworks
export NBTEVO_RUNTIME_DIR=/opt/id6-private/runtime
export PATH="$QNX_HOST/usr/bin:$PATH"
ntoarm-gcc -dumpmachine
ntoarm-gcc -dumpversion
qcc -V
sh build.sh
```

This upstream script compiles its standard group in the isolated tree. Leave the feature flags unchanged. For MTools use the compiler commands from its separate build with Linux paths and no package rewrites. The original build_mtools.sh hardcodes a Windows scratch directory and the older PowerShell script omits the accent helper.

```bash
cd "$LAB/qnx-review/source/native"
set -e
for pair in snow:snow picture_tool:picture accent_tool:accent; do
  qcc -V4.4.2,gcc_ntoarmv7le -Wc,-std=gnu99 -Wall -Wextra -Werror -O2 \
    -Imtools/include -Isrc "mtools/src/${pair%:*}.c" -Lout -lz -lm -lsocket \
    -o "out/mtools-${pair#*:}-qnx"
done
qcc -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror \
  -O2 -fno-exceptions -fPIC -shared -Imtools/include -Isrc mtools/src/mtools_plugin.cpp \
  "$NBTEVO_FRAMEWORKS_DIR/libAppFramework.A.so" "$NBTEVO_FRAMEWORKS_DIR/libCoreFramework.A.so" \
  -Wl,--allow-shlib-undefined -Wl,-soname,libMTools.so -o out/libMTools.so
file out/lib*.so out/*-qnx
set +e
```

Do not mix that output with the verified reuse checkout. A complete independent installer rebuild additionally needs the separate GPL AirPlay receiver described in [BUILD.md](source/docs/BUILD.md) and its source archive, OpenSSL 1.1.1w and libplist 2.8.1. It is unrelated to the ten apps. The optional private MCodes title table and third-party logo sources are outside the public artwork path. Static ABI review can use the following per plugin with lawfully supplied reference and candidate framework directories. It cannot certify compatibility.

```bash
python tools/audit_framework_abi.py --reference-dir "$NBTEVO_FRAMEWORKS_DIR" \
  --installed-dir /opt/id6-private/candidate --plugin out/libMCodes.so \
  --report "$LAB/results/mcodes-abi.json"
```

## 5. Windows installer for offline inspection

Use a fresh WSL shell with the venv and Go PATH from section 1. In the verified resource checkout, build an unstamped local executable only. This leaves the upstream release endpoints, key and download gates unchanged.

```bash
cd "$LAB/repo/source"
python -B tools/stage_payload.py --check &&
ID6_VERIFY_BAITERMIN=1 go test -race -timeout 40m ./... &&
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -mod=vendor -trimpath \
  -ldflags="-H windowsgui" -o "$LAB/results/Baitermin-ID6-local.exe" .
sha256sum "$LAB/results/Baitermin-ID6-local.exe"
```

Open the results folder with `explorer.exe "$(wslpath -w "$LAB/results")"` and copy to a disposable Windows user profile. With networking isolated check the package line, the ten V2 marks, unchanged compatibility notes, localisation, keyboard focus, light/dark mode and scaling. Do not connect or install. An unstamped desktop build should not fetch release updates. Never invent a version, set a release tag, replace the public key or disable signature checks to test downloads.

## 6. IDEmu and rollback

1. Disconnect external and bridged networking. Use an isolated snapshot with simulated inputs only. Record the IDEmu build, guest firmware, screen size and supported ABI. An x86-only HMI cannot run these ARM binaries. If the emulator supports only RHMI previews, limit results to XML and images.
2. Use the licensed emulator's documented plugin import or existing offline staging mechanism. Select the corresponding verified payload subfolder, preserving the folder name and filenames. If the image lacks a compatible plugin loader, Screen service, matching frameworks or the import fails a check, stop. There is no verified universal IDEmu command in this repository.
3. Start with one standalone app at 1280 × 480. Compare list hover, launch transition, M stripes and badge, masked focus, scrolling, OPTION, BACK, hide and resume against the [host frames](docs/ember/host/README.md). Repeat for the ten apps. Use read-only sample states and no actuator, diagnostic write, service reset, tuning or lighting commands.
4. Check warning colours, gauge labels, missing values, units, clipping and rapid navigation. Test all seven additional MStrobe pictures separately. Record screenshots and logs. Verify original focus and factory colour restoration only on disposable snapshots with matching authorised factory data. Never load the experimental header map.
5. On a mismatch stop the guest and revert its entire snapshot, including saved accent originals. Compare the clean baseline again. Keep transaction folders and backups intact. Do not mix versions, delete recovery files, edit hashes or force a failed restore. For Windows testing revert the disposable profile. To start over locally use another clean checkout at the recorded commit and reverify the untouched signed inputs.
6. No vehicle changes are part of this procedure. The upstream compatibility, trust, backup, rollback and transaction recovery paths must stay enabled. Keep the [licence](LICENSE), [source terms](source/LICENSE) and [third-party notices and corresponding source](source/third-party). Do not redistribute this build or licensed inputs.
