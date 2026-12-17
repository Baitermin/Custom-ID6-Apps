// Exercise the WebView's catalogue projection without starting IPC or a browser.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const context = vm.createContext({ window: {}, navigator: { language: "en" } });
const source = fs.readFileSync(path.join(__dirname, "../web/app.js"), "utf8");
vm.runInContext(source.replace(/boot\(\);\s*$/, ""), context);
const project = vm.runInContext("emberLabel", context);
let changed = 0;
for (const item of require("../apps.json")) {
  const app = Object.freeze({ Name: item.name, Display: item.display.en, Needs: "future" });
  const result = project(app);
  assert.equal(result.Name, app.Name);
  assert.equal(result.Needs, app.Needs);
  assert.equal(result.Display, app.Display);
  if (result === app) continue;
  changed++;
  assert.equal(result.Artwork, "Baitermin");
  const old = item.name === "SaveDiag" ? "Save Diagnostics" : item.name;
  assert.ok(result.Display.endsWith(app.Display.slice(old.length)));
}
assert.equal(changed, 10);
const unknown = { Name: "Other", Display: "Future app" };
assert.equal(project(unknown), unknown);
assert.equal(project({ Name: "MCodes", Display: "Fehlercodes" }).Display, "Fehlercodes");
console.log("Baitermin installer labels and compatibility notes passed");
const setCatalogue = vm.runInContext("setCatalogue", context);
const Apps = [Object.freeze({ Name: "MBoost", Display: "MBoost" })];
for (const AppsSource of ["custom", "download", "stock", "custom", "unknown", "none", undefined]) {
  setCatalogue({ Apps, AppsSource });
  const result = vm.runInContext("appList[0]", context);
  assert.equal(result.Display, "MBoost");
  assert.equal(result.Artwork, AppsSource === "custom" ? "Baitermin" : undefined);
  assert.equal(result.Name, "MBoost");
}
let choice;
context.capture = (fn) => { choice = fn; };
context.use = (v) => { context.version = v; };
vm.runInContext(`
  confirmModal = (key, body, args, fn) => capture(fn);
  selectAppVersion = v => use(v);
  state.builtInApps = "v2.0.0";
  state.appsSource = "custom";
  useAppVersion("v2.0.1");
`, context);
assert.equal(context.version, undefined);
assert.equal(typeof choice, "function");
choice();
assert.equal(context.version, "v2.0.1");
vm.runInContext('useAppVersion("v2.0.0")', context);
assert.equal(context.version, "v2.0.0");
