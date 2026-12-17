package main

import (
	"crypto/sha256"
	_ "embed"
	"encoding/hex"
	"encoding/json"
	"io"
	"io/fs"
	"sync"
)

// Display metadata only. Never used to accept a download or authorize an install.
//
//go:embed baitermin_artwork.json
var artworkReceipt []byte

type artHashes struct{ Stock, Custom string }

func classifyArtwork(files fs.FS, receipt map[string]artHashes) string {
	stock, custom := len(receipt) > 0, len(receipt) > 0
	for path, hashes := range receipt {
		f, err := files.Open(path)
		if err != nil {
			return "unknown"
		}
		h := sha256.New()
		_, err = io.Copy(h, f)
		f.Close()
		if err != nil {
			return "unknown"
		}
		sum := hex.EncodeToString(h.Sum(nil))
		stock = stock && sum == hashes.Stock
		custom = custom && sum == hashes.Custom
		if !stock && !custom {
			return "unknown"
		}
	}
	if custom && !stock {
		return "custom"
	}
	if stock && !custom {
		return "stock"
	}
	return "unknown"
}

var builtInArtwork = sync.OnceValue(func() string {
	var receipt map[string]artHashes
	if json.Unmarshal(artworkReceipt, &receipt) != nil || len(receipt) != 35 {
		return "unknown"
	}
	return classifyArtwork(embeddedPayload, receipt)
})
