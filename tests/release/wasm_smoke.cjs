const assert = require("node:assert/strict");
const { CompiledRule, get_core_info_wasm } = require("../../wasm/pkg/jsonlogic_fast_wasm.js");

const info = JSON.parse(get_core_info_wasm());
assert.equal(info.version, process.argv[2]);
assert.equal(info.parallelism, "sequential");
const rule = new CompiledRule('{">=":[{"var":"subtotal"},50]}');
try {
  const orders = [{ subtotal: 50 }, { subtotal: 49 }];
  assert.equal(JSON.parse(rule.evaluate(JSON.stringify(orders[0]))), true);
  assert.deepEqual(JSON.parse(rule.evaluate_batch(JSON.stringify(orders))), [true, false]);
  console.log("WASM smoke passed", info.version);
} finally {
  rule.free();
}
