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
  if (result.Display === app.Display) continue;
  changed++;
  assert.match(result.Display, /^Baitermin /);
  const old = item.name === "SaveDiag" ? "Save Diagnostics" : item.name;
  assert.ok(result.Display.endsWith(app.Display.slice(old.length)));
}
assert.equal(changed, 10);
const unknown = { Name: "Other", Display: "Future app" };
assert.equal(project(unknown), unknown);
assert.equal(project({ Name: "MCodes", Display: "Fehlercodes" }).Display, "Baitermin Diagnostics · Fehlercodes");
console.log("Baitermin installer labels and compatibility notes passed");
