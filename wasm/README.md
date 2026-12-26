# jsonlogic-fast for WebAssembly

[![crates.io](https://img.shields.io/crates/v/jsonlogic-fast.svg)](https://crates.io/crates/jsonlogic-fast)
[![PyPI](https://img.shields.io/pypi/v/jsonlogic-fast.svg)](https://pypi.org/project/jsonlogic-fast/)
[![docs.rs](https://docs.rs/jsonlogic-fast/badge.svg)](https://docs.rs/jsonlogic-fast)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-MIT)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-APACHE)

**Fast, deterministic JSON Logic for WebAssembly.** Run the Rust evaluator in the browser. Use `evaluate_wasm` for a single decision or `CompiledRule` to reuse the parsed rule across inputs.

## Quick installation

With Rust and `wasm-pack` installed, run these commands from the [repository root](https://github.com/Julio-Patron/jsonlogic-fast). The build creates the local `jsonlogic-fast-wasm` package in `wasm/pkg`.

```bash
rustup target add wasm32-unknown-unknown
cd wasm
wasm-pack build --target web
```

From your Vite project, install the generated package using its local path.

```bash
npm install /absolute/path/to/jsonlogic-fast/wasm/pkg
```

The [browser demo](https://github.com/Julio-Patron/jsonlogic-fast/tree/main/examples/browser_wasm_demo) already links to `wasm/pkg`. To try it, run `cd examples/browser_wasm_demo` from the repository root, then `npm ci` and `npm run dev`.

## Code examples

An order qualifies for free shipping when its subtotal is at least 50. Use one `CompiledRule` to check the first order, then evaluate both orders in a batch. Only the first qualifies.

```javascript
import init, { CompiledRule } from "jsonlogic-fast-wasm";

await init();
const rule = new CompiledRule('{">=":[{"var":"subtotal"},50]}');
try {
  const orders = [{ subtotal: 50 }, { subtotal: 49 }];
  const first = JSON.parse(rule.evaluate(JSON.stringify(orders[0])));
  const batch = JSON.parse(rule.evaluate_batch(JSON.stringify(orders)));
  console.log(first); // true
  console.log(batch); // [true, false]
} finally {
  rule.free();
}
```

Call `await init()` once before creating a rule. Pass the whole batch as one JSON array string and parse the result with `JSON.parse`. The `finally` block releases the rule even if evaluation throws.

WebAssembly processes batches sequentially and preserves input order. An invalid batch JSON string throws. Within a valid array, failed evaluations produce `null`. Use `evaluate_batch_detailed_wasm` for per-item errors or `evaluate_batch_strict_wasm` to stop at the first failure.

## Performance

Reuse the same `CompiledRule` across calls to avoid parsing the rule repeatedly. For browser measurements, initialize the module first and time the calls with `performance.now()`. Include `JSON.stringify` and `JSON.parse` when measuring the full cost to your application.

The [Python benchmarks](https://github.com/Julio-Patron/jsonlogic-fast/blob/v0.2.2/README.md#benchmarks) measure the PyO3 binding. Browser performance depends on the JavaScript engine, input sizes and serialization costs.

## Determinism and compatibility

For a fixed engine version, the same supported rule and JSON input produce the same result. Rust, Python and WebAssembly agreed with the JavaScript reference implementation in [20,000 scenarios](https://github.com/Julio-Patron/jsonlogic-fast/blob/v0.2.2/README.md#determinism-and-compatibility) covering six operators. See [operator support and known differences](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/COMPATIBILITY.md).

## License

Choose either the [MIT license](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-MIT) or the [Apache License 2.0](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-APACHE).
