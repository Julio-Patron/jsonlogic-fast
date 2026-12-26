# jsonlogic-fast for Python

[![crates.io](https://img.shields.io/crates/v/jsonlogic-fast.svg)](https://crates.io/crates/jsonlogic-fast)
[![PyPI](https://img.shields.io/pypi/v/jsonlogic-fast.svg)](https://pypi.org/project/jsonlogic-fast/)
[![docs.rs](https://docs.rs/jsonlogic-fast/badge.svg)](https://docs.rs/jsonlogic-fast)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-MIT)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-APACHE)

**Fast, deterministic JSON Logic for Python.** The PyO3 binding runs the Rust evaluator and returns native Python values. Use `jsonlogic_fast.evaluate` for a single decision or `CompiledRule` to reuse the parsed rule across inputs.

## Quick installation

Install in a Python 3.9+ environment. The wheel has no additional Python runtime dependencies.

```bash
pip install jsonlogic-fast
```

## Code examples

An order qualifies for free shipping when its subtotal is at least 50. Use one `CompiledRule` to check the first order, then evaluate both orders in a batch. Only the first qualifies.

```python
import jsonlogic_fast

rule = jsonlogic_fast.CompiledRule('{">=":[{"var":"subtotal"},50]}')
orders = ['{"subtotal":50}', '{"subtotal":49}']

assert rule.evaluate(orders[0]) is True
assert rule.evaluate_batch(orders) == [True, False]
```

Pass JSON strings for the rule and each order. For dictionaries, call `json.dumps` on each one first. The batch method takes a list of strings and returns a list in input order.

A single invalid input raises `ValueError`. In a batch, `CompiledRule.evaluate_batch` substitutes `None` for failed items. Use `jsonlogic_fast.evaluate_batch_detailed` for per-item errors or `jsonlogic_fast.evaluate_batch_strict` to stop at the first failure.

## Performance

We compared **jsonlogic-fast 0.2.2** with **json-logic 0.7.0a0** on an AMD Ryzen 7 7730U running Windows 11 x64, CPython 3.14.8 and Rust 1.100.1 in release mode.

| Rule | Python API | Ops/sec | Mean µs/op | Speedup |
| --- | --- | ---: | ---: | ---: |
| Simple | json-logic 0.7.0a0 | 279,750 | 3.575 | 1.00× |
| Simple | jsonlogic-fast · `evaluate` | 416,434 | 2.401 | 1.49× |
| Simple | jsonlogic-fast · `CompiledRule.evaluate` | 739,760 | 1.352 | 2.64× |
| Complex | json-logic 0.7.0a0 | 73,452 | 13.614 | 1.00× |
| Complex | jsonlogic-fast · `evaluate` | 105,541 | 9.475 | 1.44× |
| Complex | jsonlogic-fast · `CompiledRule.evaluate` | 250,874 | 3.986 | 3.42× |

The simple rule checks the subtotal. The complex rule combines customer tier, price and quantity to choose a shipping rate. Each row covers six rounds of 10,000 individual calls. The baseline received dictionaries and the Rust binding received JSON strings. Input preparation, rule construction and batch parallelism were outside the measurement. [Reproduce the benchmarks](https://github.com/Julio-Patron/jsonlogic-fast/blob/v0.2.2/README.md#benchmarks).

## Determinism and compatibility

For a fixed engine version, the same supported rule and JSON input produce the same result. Rust, Python and WebAssembly agreed with the JavaScript reference implementation in [20,000 scenarios](https://github.com/Julio-Patron/jsonlogic-fast/blob/v0.2.2/README.md#determinism-and-compatibility) covering six operators. See [operator support and known differences](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/COMPATIBILITY.md).

## License

Choose either the [MIT license](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-MIT) or the [Apache License 2.0](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-APACHE).
