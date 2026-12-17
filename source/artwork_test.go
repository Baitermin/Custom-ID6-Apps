package main

import (
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"os"
	"testing"
	"testing/fstest"
)

func TestArtworkReceipt(t *testing.T) {
	var entries map[string]artHashes
	if json.Unmarshal(artworkReceipt, &entries) != nil || len(entries) != 35 {
		t.Fatal("incomplete artwork receipt")
	}
	for name, pair := range entries {
		if len(pair.Custom) != 64 || len(pair.Stock) != 64 {
			t.Fatal(name)
		}
	}
}

func TestArtworkOrigin(t *testing.T) {
	a, b := []byte("original"), []byte("custom")
	pair := artHashes{fmt.Sprintf("%x", sha256.Sum256(a)), fmt.Sprintf("%x", sha256.Sum256(b))}
	receipt := map[string]artHashes{"one": pair, "two": pair}
	files := fstest.MapFS{}
	check := func(want string) {
		t.Helper()
		if got := classifyArtwork(files, receipt); got != want {
			t.Fatalf("got %s, want %s", got, want)
		}
	}
	files["one"] = &fstest.MapFile{Data: a}
	check("unknown")
	files["two"] = &fstest.MapFile{Data: a}
	check("stock")
	files["one"].Data = b
	check("unknown")
	files["two"].Data = b
	check("custom")
	files["two"].Data = []byte("changed")
	check("unknown")
}

// Run explicitly after staging. Ordinary upstream builds can embed other versions.
func TestStagedBaiterminArtwork(t *testing.T) {
	if os.Getenv("ID6_VERIFY_BAITERMIN") != "1" {
		t.Skip("requires staged Baitermin payload")
	}
	if got := builtInArtwork(); got != "custom" {
		t.Fatalf("expected Baitermin art, got %s", got)
	}
}
