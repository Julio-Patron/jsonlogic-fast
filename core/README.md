# jsonlogic-fast for Rust

[![crates.io](https://img.shields.io/crates/v/jsonlogic-fast.svg)](https://crates.io/crates/jsonlogic-fast)
[![PyPI](https://img.shields.io/pypi/v/jsonlogic-fast.svg)](https://pypi.org/project/jsonlogic-fast/)
[![docs.rs](https://docs.rs/jsonlogic-fast/badge.svg)](https://docs.rs/jsonlogic-fast)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-MIT)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-APACHE)

**Fast, deterministic JSON Logic for Rust.** Use `jsonlogic_fast::evaluate` for a single decision or `CompiledRule` to reuse the parsed rule across inputs.

## Quick installation

Run in your Cargo project with Rust 1.80 or newer.

```bash
cargo add jsonlogic-fast
```

## Code examples

An order qualifies for free shipping when its subtotal is at least 50. Use one `CompiledRule` to check the first order, then evaluate both orders in a batch. Only the first qualifies.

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

The crate returns `serde_json::Value` for a single result and a vector of values for a batch. If your input is already a `serde_json::Value`, pass it to `rule.evaluate_value(&context)` to skip input parsing.

Native batches use Rayon and preserve input order. `CompiledRule::evaluate_batch` substitutes `Value::Null` for failed items. Use the free function `evaluate_batch_detailed` for per-item errors or `evaluate_batch_strict` to stop at the first failure. See the [Rust API reference](https://docs.rs/jsonlogic-fast).

## Performance

`CompiledRule` parses the rule once. To measure single evaluations and a 10,000-item numeric batch on your machine, run the [Criterion benchmarks](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/core/benches/bench.rs) from the repository root.

```bash
cargo bench -p jsonlogic-fast --bench bench
```

The [Python benchmarks](https://github.com/Julio-Patron/jsonlogic-fast/blob/v0.2.2/README.md#benchmarks) measure calls through PyO3, including conversion to native Python values.

## Determinism and compatibility

For a fixed engine version, the same supported rule and JSON input produce the same result. Rust, Python and WebAssembly agreed with the JavaScript reference implementation in [20,000 scenarios](https://github.com/Julio-Patron/jsonlogic-fast/blob/v0.2.2/README.md#determinism-and-compatibility) covering six operators. See [operator support and known differences](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/COMPATIBILITY.md).

## License

Choose either the [MIT license](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-MIT) or the [Apache License 2.0](https://github.com/Julio-Patron/jsonlogic-fast/blob/main/LICENSE-APACHE).
