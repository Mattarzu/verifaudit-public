// Optional development check. Run from the repository root with Node.js 18+.
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const {spawnSync} = require("node:child_process");
const vm = require("node:vm");

const html = fs.readFileSync("docs/index.html", "utf8");
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
function element() {
  return {
    dataset:{}, children:[],
    replaceChildren() { this.children = []; },
    append(...items) { this.children.push(...items); }
  };
}
const elements = Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(m => [m[1], element()]));
const context = vm.createContext({
  navigator:{language:"es"},
  document:{documentElement:{}, getElementById:id => elements[id], createElement:element}
});
vm.runInContext(script, context);
const read = id => JSON.parse(elements[id].textContent);
const click = id => elements[id].onclick();
const verdict = () => read("report").verdict;
assert.deepEqual(read("record"), JSON.parse(fs.readFileSync("examples/after-edit.json","utf8")));
assert.equal(verdict(),"insufficient");
assert.equal(elements.verdict.textContent,"Falta evidencia");
click("integration");
assert.equal(verdict(),"supported");
click("failure");
assert.equal(verdict(),"contradicted");
click("undo");
assert.equal(verdict(),"supported");
click("lang");
assert.equal(elements.verdict.textContent,"Claim supported");
click("edit");
assert.equal(verdict(),"insufficient");
click("reset");
for (let i=0; i<4; i++) click("undo");
assert.equal(elements.undo.disabled,true);
assert.deepEqual(read("report").suites,{unit:"missing",integration:"missing"});
for (let i=0; i<101; i++) click("unit");
assert.equal(elements.unit.disabled,true);
assert.equal(read("record").events.length,101);
click("reset");
assert.equal(elements.unit.disabled,false);

const cases = vm.runInContext(`
  const samples = [];
  function visit(history) {
    samples.push([{required,events:[...history,{claim:"all_passed"}]},review(history)]);
    if (history.length < 5) for (const action of Object.values(actions)) visit([...history,action]);
  }
  visit([]);
  JSON.stringify(samples);
`,context);
const check = spawnSync(process.env.PYTHON || "python3", ["-BS","-c",`
import json, sys
from verifaudit import audit
samples = json.load(sys.stdin)
for doc, preview in samples:
    result = audit(doc, explain=True)
    if result != preview:
        raise ValueError((doc, result, preview))
print(f"{len(samples)} demo histories matched Python")
`], {input:cases, encoding:"utf8"});
if (check.error) throw check.error;
assert.equal(check.status,0,check.stderr);
process.stdout.write(check.stdout);
