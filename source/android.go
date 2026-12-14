//go:build android

package main

/*
#include <stdlib.h>
*/
import "C"

import (
	"encoding/hex"
	"encoding/json"
	"net"
	"os"
	"strings"
	"sync"
	"unsafe"
)

// The Android app (android/) loads this as libid6installer.so; bridge_android.c is its JNI side.

var (
	androidHost = newQueueHost()
	androidApp  = &app{w: androidHost}
	addrsMu     sync.Mutex
	addrs       []net.Addr
)

//export ID6Init
func ID6Init(filesDir, keyHex *C.char) {
	dir := C.GoString(filesDir)
	// Settings, the action log and diagnostics all go in the app's own folder.
	_ = os.Setenv("HOME", dir)
	_ = os.Setenv("XDG_CONFIG_HOME", dir)
	if key, err := hex.DecodeString(C.GoString(keyHex)); err == nil && len(key) == 32 {
		protectPassword = func(p []byte) ([]byte, error) { return sealWithKey(key, p) }
		unprotectPassword = func(p []byte) ([]byte, error) { return openWithKey(key, p) }
	}
	localAddrs = func() ([]net.Addr, error) {
		addrsMu.Lock()
		defer addrsMu.Unlock()
		return append([]net.Addr(nil), addrs...), nil
	}
}

// ID6SetLocalAddrs takes the USB Ethernet network's IPv4 addresses, comma-separated (Android refuses apps the
// interface list).
//
//export ID6SetLocalAddrs
func ID6SetLocalAddrs(csv *C.char) {
	var list []net.Addr
	for _, text := range strings.Split(C.GoString(csv), ",") {
		if ip := net.ParseIP(strings.TrimSpace(text)).To4(); ip != nil {
			list = append(list, &net.IPNet{IP: ip, Mask: net.CIDRMask(16, 32)})
		}
	}
	addrsMu.Lock()
	addrs = list
	addrsMu.Unlock()
}

//export ID6Call
func ID6Call(name, argsJSON *C.char) *C.char {
	return C.CString(asciiJSON(callBinding(bindings(androidApp), C.GoString(name), C.GoString(argsJSON))))
}

// ID6NextEvent blocks until the next event.
//
//export ID6NextEvent
func ID6NextEvent() *C.char {
	out, _ := json.Marshal(androidHost.next())
	return C.CString(asciiJSON(string(out)))
}

//export ID6Free
func ID6Free(p *C.char) { C.free(unsafe.Pointer(p)) }

func main() {}
