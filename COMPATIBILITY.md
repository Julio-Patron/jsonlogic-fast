# JSON Logic compatibility

Rust, Python and WebAssembly use the same [jsonlogic](https://crates.io/crates/jsonlogic) evaluator. The table lists the operators recognized by the dependency pinned in [Cargo.lock](Cargo.lock).

| Category | Operators |
| --- | --- |
| Data access | `var`, `missing`, `missing_some` |
| Logic | `if`, `==`, `===`, `!=`, `!==`, `!`, `!!`, `or`, `and` |
| Comparison | `>`, `>=`, `<`, `<=`, `max`, `min` |
| Arithmetic | `+`, `-`, `*`, `/`, `%` |
| Strings | `cat`, `substr`, `in` |
| Arrays | `map`, `filter`, `reduce`, `all`, `none`, `some`, `merge`, `in` |
| Diagnostics | `log` |

## Batch errors

All variants preserve input order. Invalid rule JSON fails the entire call. In WebAssembly, a malformed batch array also fails the entire call.

| Function | Behavior on an item error |
| --- | --- |
| `evaluate_batch` and `CompiledRule.evaluate_batch` | Return `null` at that index (`None` in Python). |
| `evaluate_batch_detailed` | Report the error alongside the result for that item. |
| `evaluate_batch_numeric` | Fail the batch on evaluation or numeric conversion errors. |
| `evaluate_batch_numeric_detailed` | Return `0.0` and an error for that item. Check the error field to distinguish a valid zero. |
| `evaluate_batch_strict` | Evaluate sequentially and stop at the first input or evaluation error. |
| `evaluate_batch_numeric_strict` | Run strict evaluation first, then convert results in order until the first conversion error. |

WebAssembly free functions use the `_wasm` suffix. In Python, `evaluate_batch_numeric_detailed` returns parallel lists of values and errors. An empty error string indicates success.

## Limits and verification

Numeric conversion uses `f64`, so very large integers and decimal fractions can lose precision. The bindings do not expose custom operators.

The [compatibility tests](core/tests/compatibility.rs) cover representative operators. The [property tests](core/tests/proptest.rs) exercise malformed inputs and arithmetic edge cases. See the [README](README.md#determinism-and-compatibility) for the scope of the cross-runtime comparison.
