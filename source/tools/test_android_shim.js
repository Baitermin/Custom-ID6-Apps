// The Android page bridge (android/app/src/main/assets/shim.js) with a fake ID6Native: what reaches Go must be
// plain ASCII JSON (the JNI side reads Java's modified UTF-8, which garbles é, emoji...), and decode back exactly.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const sent = [];
const window = {};
const ID6Native = { call(name, argsJson) { sent.push(argsJson); return JSON.stringify({ result: "" }); } };
vm.runInNewContext(fs.readFileSync(path.join(__dirname, "../../android/app/src/main/assets/shim.js"), "utf8"),
  { window, ID6Native, JSON, Promise, Array });
const password = "pässwörd-é-€-😀\"\\";
window.goConnect({ Password: password });
assert.equal(sent.length, 1);
assert.match(sent[0], /^[\x20-\x7e]*$/, "non-ASCII reached the JNI call: " + sent[0]);
assert.deepEqual(JSON.parse(sent[0]), [{ Password: password }]);
console.log("android shim ok");
