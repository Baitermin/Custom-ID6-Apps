package main

import (
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
	"testing"
	"time"
)

const saveDiagGolden = "native/plugin/savediag-snapshot.sh"

func TestSaveDiagScriptIsTheGoldenFile(t *testing.T) {
	got := saveDiagScript(diagSections, saveDiagWorkers())
	if os.Getenv("UPDATE_SAVEDIAG") == "1" {
		if err := os.WriteFile(saveDiagGolden, []byte(got), 0o755); err != nil {
			t.Fatal(err)
		}
	}
	want, err := os.ReadFile(saveDiagGolden)
	if err != nil {
		t.Fatalf("%v (run UPDATE_SAVEDIAG=1 go test -run SaveDiagScriptIsTheGoldenFile .)", err)
	}
	if string(want) != got {
		t.Fatalf("%s is out of date: the pull's sections changed. Run UPDATE_SAVEDIAG=1 go test -run SaveDiagScriptIsTheGoldenFile .", saveDiagGolden)
	}
}

func TestSaveDiagCoversEveryPullSectionButHashes(t *testing.T) {
	var want, got []string
	for _, s := range diagSections {
		if s.key != "hashes" && s.key != "savediag" {
			want = append(want, s.key)
		}
	}
	seen := map[string]bool{}
	for _, k := range append(append([]string{}, saveDiagPass1...), saveDiagPass2...) {
		if seen[k] {
			t.Errorf("%s is in the snapshot twice", k)
		}
		seen[k] = true
		got = append(got, k)
	}
	sort.Strings(want)
	sort.Strings(got)
	if strings.Join(want, ",") != strings.Join(got, ",") {
		t.Fatalf("snapshot sections %v, pull sections %v", got, want)
	}
}

func TestSaveDiagNeverSubscribes(t *testing.T) {
	script := saveDiagScript(diagSections, saveDiagWorkers())
	if strings.Contains(script, "--subscribe") {
		t.Fatal("the snapshot sends the 05.00 Notification Set (--subscribe), which rebooted M cars (issue 24)")
	}
	if !strings.Contains(script, "--vehicle-probe") {
		t.Fatal("the vehicle section is missing")
	}
}

func TestSaveDiagWaitsForCarWorkersOnly(t *testing.T) {
	w := strings.Join(saveDiagWorkers(), " ")
	for _, name := range []string{"mboost-collector-qnx", "mstrobe-qnx", "mhybrid-qnx"} {
		if !strings.Contains(w, name) {
			t.Errorf("%s missing from %q", name, w)
		}
	}
	for _, name := range []string{"airplay-receiver-qnx", "mtools-snow-qnx", "savediag-snapshot.sh"} {
		if strings.Contains(w, name) {
			t.Errorf("%s should not hold up the module checks", name)
		}
	}
}

// saveDiagHost runs a snapshot script built from fake sections on the PC.
type saveDiagHost struct {
	t    *testing.T
	sh   string
	root string
	env  []string
}

func newSaveDiagHost(t *testing.T) *saveDiagHost {
	sh, err := exec.LookPath("sh")
	if err != nil {
		t.Skip("no sh")
	}
	root := t.TempDir()
	return &saveDiagHost{t: t, sh: sh, root: root, env: []string{"SAVEDIAG_ROOT=" + root, "SAVEDIAG_FREE_KB=500000", "SAVEDIAG_PS=true"}}
}

func (h *saveDiagHost) run(sections []diagSection, workers []string, extra ...string) string {
	h.t.Helper()
	script := filepath.Join(h.t.TempDir(), "s.sh")
	if err := os.WriteFile(script, []byte(saveDiagScript(sections, workers)), 0o755); err != nil {
		h.t.Fatal(err)
	}
	cmd := exec.Command(h.sh, script)
	cmd.Env = append(append(os.Environ(), h.env...), extra...)
	out, err := cmd.CombinedOutput()
	if err != nil {
		h.t.Fatalf("script failed: %v\n%s", err, out)
	}
	return string(out)
}

func (h *saveDiagHost) files(pattern string) []string {
	m, _ := filepath.Glob(filepath.Join(h.root, "SaveDiag", "snapshots", pattern))
	return m
}

var saveDiagSmall = []diagSection{
	{"syslog", "", "echo 'syslog line'\n"},
	{"lighting", "", "echo 'module line'\n"},
}

func TestSaveDiagHostRunWritesOneSnapshotWithHeader(t *testing.T) {
	h := newSaveDiagHost(t)
	out := h.run(saveDiagSmall, nil)
	if !regexp.MustCompile(`(?m)^DONE snapshot-\d{8}-\d{6}\.txt \d+$`).MatchString(out) {
		t.Fatalf("no DONE line:\n%s", out)
	}
	if !strings.Contains(out, "P syslog\n") || !strings.Contains(out, "P lighting\n") {
		t.Fatalf("progress lines missing:\n%s", out)
	}
	txt, part := h.files("snapshot-*.txt"), h.files("*.part")
	if len(txt) != 1 || len(part) != 0 {
		t.Fatalf("txt %v part %v", txt, part)
	}
	body, _ := os.ReadFile(txt[0])
	for _, want := range []string{"=== Save Diagnostics snapshot", "-- installed apps --", "syslog line", "module line"} {
		if !strings.Contains(string(body), want) {
			t.Errorf("snapshot lacks %q:\n%s", want, body)
		}
	}
}

func TestSaveDiagHostCapsASnapshotAt3MB(t *testing.T) {
	h := newSaveDiagHost(t)
	big := []diagSection{{"syslog", "", "dd if=/dev/zero bs=1024 count=51200 2>/dev/null\n"}, {"trace", "", "echo after\n"}}
	out := h.run(big, nil)
	if !strings.Contains(out, "\nF\n") || !strings.Contains(out, "DONE ") {
		t.Fatalf("want F and DONE:\n%s", out)
	}
	st, err := os.Stat(h.files("snapshot-*.txt")[0])
	if err != nil {
		t.Fatal(err)
	}
	if st.Size() > 3*1024*1024 {
		t.Fatalf("snapshot is %d bytes, over 3 MB", st.Size())
	}
}

func TestSaveDiagHostKeepsFiveAndCleansParts(t *testing.T) {
	h := newSaveDiagHost(t)
	dir := filepath.Join(h.root, "SaveDiag", "snapshots")
	if err := os.MkdirAll(dir, 0o755); err != nil {
		t.Fatal(err)
	}
	for _, n := range []string{"snapshot-20260101-000001.txt", "snapshot-20260101-000002.txt", "snapshot-20260101-000003.txt",
		"snapshot-20260101-000004.txt", "snapshot-20260101-000005.txt", "snapshot-20260101-000006.txt.part"} {
		os.WriteFile(filepath.Join(dir, n), []byte("old"), 0o644)
	}
	h.run(saveDiagSmall, nil)
	txt := h.files("snapshot-*.txt")
	if len(txt) != 5 || len(h.files("*.part")) != 0 {
		t.Fatalf("txt %v part %v", txt, h.files("*.part"))
	}
	if filepath.Base(txt[0]) != "snapshot-20260101-000002.txt" {
		t.Fatalf("the oldest was not the one deleted: %v", txt)
	}
}

func TestSaveDiagHostRefusesWithLittleSpace(t *testing.T) {
	h := newSaveDiagHost(t)
	out := h.run(saveDiagSmall, nil, "SAVEDIAG_FREE_KB=50000")
	if strings.TrimSpace(out) != "E space" || len(h.files("*")) != 0 {
		t.Fatalf("out %q files %v", out, h.files("*"))
	}
}

func TestSaveDiagHostStopsWhenSpaceRunsLow(t *testing.T) {
	h := newSaveDiagHost(t)
	free := filepath.Join(t.TempDir(), "free")
	os.WriteFile(free, []byte("500000\n"), 0o644)
	low := []diagSection{{"syslog", "", "echo first; echo 50000 > \"$SAVEDIAG_FREE_KB_FILE\"\n"}, {"trace", "", "echo second\n"}}
	out := h.run(low, nil, "SAVEDIAG_FREE_KB_FILE="+free)
	if !strings.Contains(out, "\nL\n") || !strings.Contains(out, "DONE ") || strings.Contains(out, "P trace") {
		t.Fatalf("want L, DONE and no trace section:\n%s", out)
	}
}

func TestSaveDiagHostSkipsModuleChecksWhileAWorkerRuns(t *testing.T) {
	h := newSaveDiagHost(t)
	out := h.run(saveDiagSmall, []string{"mhybrid-qnx"}, "SAVEDIAG_PS=echo /var/opt/hmi/data/ID5/Plugins/MHybrid/mhybrid-qnx", "SAVEDIAG_WAIT_S=1")
	if !strings.Contains(out, "W mhybrid-qnx\n") || !strings.Contains(out, "K mhybrid-qnx\n") || strings.Contains(out, "P lighting") {
		t.Fatalf("want W, K and no module section:\n%s", out)
	}
	if !strings.Contains(out, "DONE ") {
		t.Fatalf("no DONE:\n%s", out)
	}
}

func TestSaveDiagHostRefusesASecondSave(t *testing.T) {
	h := newSaveDiagHost(t)
	lock := filepath.Join(h.root, "SaveDiag", "saving")
	os.MkdirAll(lock, 0o755)
	pid, err := exec.Command(h.sh, "-c", "sleep 20 >/dev/null 2>&1 & echo $!").Output() // a save still running
	if err != nil {
		t.Fatal(err)
	}
	os.WriteFile(filepath.Join(lock, "pid"), pid, 0o644)
	out := h.run(saveDiagSmall, nil)
	if strings.TrimSpace(out) != "E busy" {
		t.Fatalf("out %q", out)
	}
	os.WriteFile(filepath.Join(lock, "pid"), []byte("999999\n"), 0o644) // a save cut off by a restart
	if out := h.run(saveDiagSmall, nil); !strings.Contains(out, "DONE ") {
		t.Fatalf("a stale lock blocked saving:\n%s", out)
	}
}

func TestSaveDiagHostQuickSectionsDoNotWaitForTheTimeLimit(t *testing.T) {
	h := newSaveDiagHost(t)
	started := time.Now()
	h.run([]diagSection{{"syslog", "", "echo a\n"}, {"trace", "", "echo b\n"}, {"most", "", "echo c\n"}}, nil)
	if d := time.Since(started); d > 10*time.Second {
		t.Fatalf("three quick sections took %v: something holds a section's output open", d)
	}
}

func TestSaveDiagHostCutsOffAHungSection(t *testing.T) {
	h := newSaveDiagHost(t)
	started := time.Now()
	out := h.run([]diagSection{{"syslog", "", "echo before; sleep 30; echo never\n"}, {"trace", "", "echo after\n"}}, nil, "SAVEDIAG_SECTION_S=2")
	if d := time.Since(started); d > 15*time.Second {
		t.Fatalf("a hung section held the save for %v", d)
	}
	if !strings.Contains(out, "P trace") || !strings.Contains(out, "DONE ") {
		t.Fatalf("the save did not carry on after the hung section:\n%s", out)
	}
}
