# Repository guidelines

## Where to make changes

- Keep shared JSON-Logic behavior in `core/src/lib.rs`. It delegates operators to `jsonlogic::apply`. `CompiledRule` caches a parsed rule, and `validate_rule` evaluates against a sample context.
- Keep numeric coercion in `core/src/extract.rs` and errors in `core/src/error.rs`. Never include input values in coercion errors. Binding tests depend on the error text.
- For shared API changes, update the PyO3 wrappers and module registration in `python/src/lib.rs` and the wasm-bindgen exports in `wasm/src/lib.rs`. WASM free functions use the `_wasm` suffix.
- Python batches take a list of JSON strings. WASM batches take one JSON array string. Preserve Python's native results, explicit JSON variants, and `ValueError` mapping. WASM returns JSON strings for structured results and throws string errors.

## Batch behavior

Preserve input order. Keep Rayon behind the non-WASM target guard in `map_contexts`. WASM uses sequential iteration.

- `evaluate_batch` substitutes `null` for failed items. Invalid rule JSON fails the whole call.
- Detailed variants report errors per item. Numeric failures use `0.0`. Python's numeric detailed result is a `(values, errors)` tuple with an empty string for each success.
- `evaluate_batch_numeric` fails if any item fails. Keep both strict variants sequential so they stop at the first failure.

## Local checks

Run from the repository root. Use stable Rust for development. The minimum Rust versions are 1.80 for core and WASM and 1.83 for Python.

```sh
cargo fmt --all --check
cargo clippy --workspace --all-targets -- -D warnings
cargo test -p jsonlogic-fast --locked
cargo test --workspace
```

Add regression tests alongside the affected code. Core integration suites can run separately with `cargo test -p jsonlogic-fast --test compatibility` or `--test proptest`. Update `COMPATIBILITY.md` when operator behavior changes.

On a POSIX shell, `make ci` runs formatting, linting, workspace tests and both binding suites. Its formatting step rewrites files. In PowerShell, run the Cargo checks above and the following binding checks.

Rebuild the Python extension after Rust changes so pytest loads the current code. The root uv project requires Python 3.10+ and includes maturin and pytest.

```powershell
uv run maturin develop --release --manifest-path python/Cargo.toml
uv run python -m pytest tests/python -v
```

For WASM runtime tests, install Node.js, `wasm-pack` and the `wasm32-unknown-unknown` Rust target. Run from `wasm/`.

```powershell
Push-Location wasm
try { wasm-pack test --node } finally { Pop-Location }
```

## Versioning

For PRs touching `core/`, `python/` or `wasm/`, `scripts/check_version.py` checks that the workspace version exceeds the published crates.io version. Keep the root workspace version, both bindings' core dependency versions and `python/pyproject.toml` in sync. Refresh the tracked `Cargo.lock` with Cargo and update `CHANGELOG.md` for version bumps. See `CONTRIBUTING.md` for release steps.
