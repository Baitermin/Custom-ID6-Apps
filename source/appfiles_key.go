package main

// packPublicKey checks the app files the installer downloads (appfiles.go): the public half of the owner's
// signing key, base64. The owner makes the key pair once with `go run ./tools/packkey new KEYFILE`, which prints
// this line; the private key file stays outside git. Empty: app downloads are off.
var packPublicKey = ""
