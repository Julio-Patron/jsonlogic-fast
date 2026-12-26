# jsonlogic-fast

[![crates.io](https://img.shields.io/crates/v/jsonlogic-fast.svg)](https://crates.io/crates/jsonlogic-fast)
[![PyPI](https://img.shields.io/pypi/v/jsonlogic-fast.svg)](https://pypi.org/project/jsonlogic-fast/)
[![docs.rs](https://docs.rs/jsonlogic-fast/badge.svg)](https://docs.rs/jsonlogic-fast)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-MIT)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-APACHE)

**Fast, deterministic JSON Logic for Rust, Python and WebAssembly.** Write a rule once and run it in a Rust application, a Python process or a browser. All three use the same Rust evaluator.

In our Python benchmarks for **v0.2.2**, `CompiledRule.evaluate` averaged **1.352 µs** for a simple comparison and **3.986 µs** for a nested condition. That’s **2.64×** and **3.42×** the throughput of `json-logic 0.7.0a0` for the [same rules](#benchmarks).

[Install](#quick-installation) · [Rust](#rust) · [Python](#python) · [WebAssembly](#webassembly-and-javascript) · [Determinism](#determinism-and-compatibility)

## Benchmarks

We compared **jsonlogic-fast 0.2.2** through PyO3 with **json-logic 0.7.0a0** in pure Python. We ran both on an AMD Ryzen 7 7730U with Windows 11 x64 and CPython 3.14.8. We built the Rust extension in release mode with Rust 1.100.1 and maturin 1.16.0.

| Rule | Python API | Ops/sec | Mean µs/op | Speedup |
| --- | --- | ---: | ---: | ---: |
| Simple | json-logic 0.7.0a0 | 279,750 | 3.575 | 1.00× |
| Simple | jsonlogic-fast · `evaluate` | 416,434 | 2.401 | 1.49× |
| Simple | jsonlogic-fast · `CompiledRule.evaluate` | 739,760 | 1.352 | 2.64× |
| Complex | json-logic 0.7.0a0 | 73,452 | 13.614 | 1.00× |
| Complex | jsonlogic-fast · `evaluate` | 105,541 | 9.475 | 1.44× |
| Complex | jsonlogic-fast · `CompiledRule.evaluate` | 250,874 | 3.986 | 3.42× |

The **simple rule** checks whether an order subtotal reaches 50. The **complex rule** looks up `customer.tier`, multiplies price by quantity and uses `and` and `if` to choose free or standard shipping.

### Why reuse a `CompiledRule`?

Calling `evaluate` parses both the rule and the input every time. `CompiledRule` parses the rule once and keeps its JSON tree in memory as a `serde_json::Value`. Each subsequent call parses only the new input. For 10,000 orders, you pay the cost of parsing the rule once instead of 10,000 times.

<details>
<summary>Measurement method and reproduction steps</summary>

Each row covers six rounds of 10,000 individual evaluations. The [benchmark script](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/benchmarks/benchmark_local.py) compares outputs during warm-up, rotates the execution order and times each round with `time.perf_counter_ns()`. Mean latency is total time divided by 60,000. Speedup is relative to `json-logic 0.7.0a0` for the same rule.

The Python implementation receives dictionaries. The Rust binding receives JSON strings. Timing includes the Python loop and result collection. Input preparation, `CompiledRule` construction and batch parallelism are outside the measurement.

From the repository root, activate a fresh virtual environment with Git and stable Rust installed. Use the pinned [Python 3-compatible revision of json-logic](https://github.com/nadirizr/json-logic-py/tree/5fda9125eab4178f8f81c7779291940e31e87bab).

```bash
python -m pip install ./python
python -m pip install six==1.17.0 "json-logic @ git+https://github.com/nadirizr/json-logic-py.git@5fda9125eab4178f8f81c7779291940e31e87bab"
python benchmarks/benchmark_local.py
```

Redirect the last command to `results.md` to save the Markdown table. Environment details go to standard error.

</details>

## Quick installation

**[Rust](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/core/README.md)** · Run in your Cargo project with Rust 1.80 or newer.

```bash
cargo add jsonlogic-fast
```

**[Python](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/python/README.md)** · Install in a Python 3.9+ environment. The wheel has no additional Python runtime dependencies.

```bash
pip install jsonlogic-fast
```

**[WebAssembly](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/wasm/README.md)** · From the repository root, use Rust and `wasm-pack` to build the browser package.

```bash
rustup target add wasm32-unknown-unknown
cd wasm
wasm-pack build --target web
```

The generated package is in `wasm/pkg`. To use it in your own Vite project, run `npm install /absolute/path/to/jsonlogic-fast/wasm/pkg` from that project. The [included browser demo](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/examples/browser_wasm_demo/package.json) already links the package locally. From the repository root, run `cd examples/browser_wasm_demo`, then `npm ci` and `npm run dev`.

## Code examples

An order qualifies for free shipping when its subtotal is at least 50. Each example uses the same `CompiledRule` for one order and then a batch. The order with a subtotal of 50 qualifies. The one with 49 does not.

```json
{ ">=": [{ "var": "subtotal" }, 50] }
```

### Rust

```rust
use jsonlogic_fast::CompiledRule;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let rule = CompiledRule::new(r#"{">=":[{"var":"subtotal"},50]}"#)?;
    let orders = [
        r#"{"subtotal":50}"#.to_owned(),
        r#"{"subtotal":49}"#.to_owned(),
    ];

    assert_eq!(rule.evaluate(&orders[0])?, true);
    assert_eq!(rule.evaluate_batch(&orders)?, [true, false]);
    Ok(())
}
```

If you already have a `serde_json::Value`, use `rule.evaluate_value(&context)` to avoid parsing the input again.

### Python

```python
import jsonlogic_fast

rule = jsonlogic_fast.CompiledRule('{">=":[{"var":"subtotal"},50]}')
orders = ['{"subtotal":50}', '{"subtotal":49}']

assert rule.evaluate(orders[0]) is True
assert rule.evaluate_batch(orders) == [True, False]
```

Python accepts a list of JSON strings for a batch and returns native Python values. Native Rust and Python batches can evaluate inputs in parallel with Rayon.

### WebAssembly and JavaScript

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

WebAssembly processes batches sequentially. Pass the whole array as one JSON string and parse the result with `JSON.parse`. Call `rule.free()` when you finish using the rule.

## Determinism and compatibility

For a fixed engine version, the same supported rule and JSON input produce the same result. Batch evaluation preserves input order even when native workers finish out of order.

For v0.2.2, we cross-checked **20,000 distinct scenarios** against the [JSON Logic operator definitions](https://jsonlogic.com/operations.html) and the [JavaScript reference implementation](https://github.com/jwadhams/json-logic-js). Rust, Python and WebAssembly agreed on every result in both individual and batch evaluations.

The check covered 10,000 subtotal comparisons and 10,000 combinations of customer tier, price and quantity. It exercised `var`, `>=`, `==`, `*`, `and` and `if`. See [compatibility and known differences](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/COMPATIBILITY.md) for the wider operator set.

### Handling invalid inputs

| If you need to… | Use | When an item fails |
| --- | --- | --- |
| Keep one result per input | `evaluate_batch` | Substitutes `null` at that position |
| Distinguish errors from valid `null` results | `evaluate_batch_detailed` | Returns a result and an error field per item |
| Stop at the first error | `evaluate_batch_strict` | Stops sequentially and reports the error |

These are free functions. In WebAssembly, append `_wasm` to their names. Invalid rule JSON fails the entire call. See the [Rust API reference](https://docs.rs/jsonlogic-fast) for numeric evaluation and error types.

## License

Choose either the [MIT license](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-MIT) or the [Apache License 2.0](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-APACHE).
