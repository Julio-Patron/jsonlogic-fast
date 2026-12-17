# Plan Integral de Auditoría Pre-Release — jsonlogic-fast

**Versión objetivo:** 0.2.0  
**Rama:** `chore/stage-1-release-readiness`  
**Fecha:** 2025-12-14  
**Estado:** Post-fix seguridad (RUSTSEC-2026-0486 aplicado)

---

## 1. Resumen Ejecutivo

| Componente | Estado |
|------------|--------|
| Core (Rust) | ✅ Build + Tests + Clippy + Fmt |
| Python (PyO3/maturin) | ⏳ Pendiente test suite Python |
| WASM (wasm-bindgen) | ⏳ Pendiente `wasm-pack test --node` |
| Seguridad (RustSec) | ✅ RUSTSEC-2026-0486 resuelto (rustix 1.1.6) |
| Versionado | ✅ 0.2.0 sincronizado en 4 ubicaciones |
| CI/CD | ✅ Workflows configurados |
| Documentación | ✅ CHANGELOG, README, COMPATIBILITY.md |

---

## 2. Checklist de Auditoría Pre-Release

### 2.1 Seguridad y Dependencias

| # | Verificación | Comando / Acción | Estado |
|---|--------------|------------------|--------|
| S-1 | `cargo audit` sin advisories | `cargo audit` | ⏳ |
| S-2 | `cargo deny` (licencias, fuentes) | `cargo deny check` | ⏳ |
| S-3 | RustSec database actualizada | `cargo audit --version` + check advisories | ⏳ |
| S-4 | No dependencias yanked en lock | `cargo metadata --format-version=1 \| jq '.packages[] \| select(.yanked == true)'` | ⏳ |
| S-5 | MSRV 1.80 respetado | `cargo msrv verify` / revisar `rust-version` | ⏳ |
| S-6 | `rustix >= 1.1.6` confirmado | `grep rustix Cargo.lock` | ✅ |

### 2.2 Core (Rust) — `jsonlogic-fast`

| # | Verificación | Comando / Acción | Estado |
|---|--------------|------------------|--------|
| C-1 | Build release | `cargo build --workspace --release` | ⏳ |
| C-2 | Tests unitarios | `cargo test -p jsonlogic-fast` | ✅ |
| C-3 | Tests compatibilidad | `cargo test -p jsonlogic-fast --test compatibility` | ✅ |
| C-4 | Property-based tests | `cargo test -p jsonlogic-fast --test proptest` | ✅ |
| C-5 | Doc-tests | `cargo test -p jsonlogic-fast --doc` | ✅ |
| C-6 | Clippy (deny warnings) | `cargo clippy -p jsonlogic-fast -- -D warnings` | ✅ |
| C-7 | Fmt check | `cargo fmt -p jsonlogic-fast --check` | ✅ |
| C-8 | Benchmarks smoke | `cargo bench -p jsonlogic-fast -- --no-run` | ⏳ |
| C-9 | `cargo doc --no-deps` | `cargo doc -p jsonlogic-fast --no-deps` | ⏳ |
| C-10 | Public API surface (no breaking) | `cargo public-api check` / revisar `lib.rs` | ⏳ |

### 2.3 Python — `jsonlogic-fast-python`

| # | Verificación | Comando / Acción | Estado |
|---|--------------|------------------|--------|
| P-1 | `maturin develop --release` | En `python/` o root con `uv` | ⏳ |
| P-2 | Test suite Python | `pytest tests/python/test_evaluate.py -v` | ⏳ |
| P-3 | Import y API smoke | `python -c "import jsonlogic_fast; print(jsonlogic_fast.__version__)"` | ⏳ |
| P-4 | Tipos de retorno (native vs `_json`) | Validar `evaluate` vs `evaluate_json` | ⏳ |
| P-5 | Error handling (ValueError) | Probar reglas/contextos inválidos | ⏳ |
| P-6 | Batch functions (`*_detailed`, `*_strict`) | Cobertura completa | ⏳ |
| P-7 | `get_core_info()` retorna JSON válido | Parsear output | ⏳ |
| P-8 | ABI3 / manylinux compatibility | Verificar `pyproject.toml` config | ⏳ |
| P-9 | `pythonize` serialization edge cases | null, bool, number, string, array, object | ⏳ |

### 2.4 WASM — `jsonlogic-fast-wasm`

| # | Verificación | Comando / Acción | Estado |
|---|--------------|------------------|--------|
| W-1 | `wasm-pack build --target nodejs` | En `wasm/` | ⏳ |
| W-2 | `wasm-pack test --node` | En `wasm/` | ⏳ |
| W-3 | API surface: free functions (`*_wasm`) | Verificar exports en `pkg/` | ⏳ |
| W-4 | `CompiledRule` methods (no suffix) | Verificar exports | ⏳ |
| W-5 | Batch functions toman JSON array string | Probar `evaluate_batch_wasm` | ⏳ |
| W-6 | Error handling: JsValue strings | Probar regla/contexto inválido | ⏳ |
| W-7 | `evaluate_numeric_wasm` / `validate_rule_wasm` | Tipos de retorno especiales | ⏳ |
| W-8 | Demo browser funciona | `cd examples/browser_wasm_demo && npm install && npm run build` | ⏳ |
| W-9 | `wasm-bindgen` version compatible | Verificar `Cargo.toml` | ⏳ |
| W-10 | Tamaño bundle (.wasm) razonable | `ls -lh pkg/*.wasm` | ⏳ |

### 2.5 Compatibilidad JSON-Logic (COMPATIBILITY.md)

| # | Verificación | Comando / Acción | Estado |
|---|--------------|------------------|--------|
| J-1 | Test suite oficial JSON-Logic | `cargo test -p jsonlogic-fast --test compatibility` | ✅ |
| J-2 | Operadores documentados vs implementados | Revisar `COMPATIBILITY.md` | ⏳ |
| J-3 | Divergencias conocidas actualizadas | Revisar `COMPATIBILITY.md` | ⏳ |
| J-4 | Edge cases: `missing`, `missing_some`, `between` | Tests específicos | ✅ |
| J-5 | Coerción numérica (`extract_f64`) | Tests `extract_f64_*` | ✅ |

### 2.6 Versionado y Metadatos

| # | Verificación | Ubicación | Estado |
|---|--------------|-----------|--------|
| V-1 | `[workspace.package] version = "0.2.0"` | `Cargo.toml` (root) | ✅ |
| V-2 | `version = "0.2.0"` | `python/pyproject.toml` | ✅ |
| V-3 | `jsonlogic-fast = { version = "0.2.0", ... }` | `python/Cargo.toml` | ✅ |
| V-4 | `jsonlogic-fast = { version = "0.2.0", ... }` | `wasm/Cargo.toml` | ✅ |
| V-5 | Tag `v0.2.0` NO existe en remoto | `git ls-remote --tags origin \| grep v0.2.0` | ✅ |
| V-6 | CHANGELOG.md tiene sección `[Unreleased]` → `0.2.0` | `CHANGELOG.md` | ✅ |
| V-7 | `scripts/check_version.py` pasa | `python3 scripts/check_version.py` | ✅ |

### 2.7 CI/CD y Publicación

| # | Verificación | Comando / Acción | Estado |
|---|--------------|------------------|--------|
| CI-1 | CI pipeline pasa en GitHub Actions | Push a rama → ver Actions | ⏳ |
| CI-2 | `publish-crates.yml` configurado (OIDC) | Revisar `.github/workflows/publish-crates.yml` | ⏳ |
| CI-3 | `publish-pypi.yml` configurado (manual) | Revisar `.github/workflows/publish-pypi.yml` | ⏳ |
| CI-4 | `dependabot.yml` activo | Revisar `.github/dependabot.yml` | ⏳ |
| CI-5 | `cargo publish --dry-run` pasa | `cargo publish --dry-run -p jsonlogic-fast` | ⏳ |
| CI-6 | `maturin build --release` genera wheel | En `python/` | ⏳ |
| CI-7 | `wasm-pack publish --dry-run` | En `wasm/` | ⏳ |

### 2.8 Documentación y Ejemplos

| # | Verificación | Acción | Estado |
|---|--------------|--------|--------|
| D-1 | README.md actualizado (badges, repo URL) | Verificar | ✅ |
| D-2 | CHANGELOG.md entrada 0.2.0 completa | Verificar | ✅ |
| D-3 | COMPATIBILITY.md actualizado | Verificar | ⏳ |
| D-4 | Ejemplos Rust en `examples/` compilan | `cargo build --examples` (si existieran) | N/A |
| D-5 | Ejemplos Python funcionan | `cd examples/python_* && python ...` | ⏳ |
| D-6 | Demo WASM browser funciona | `examples/browser_wasm_demo` | ⏳ |
| D-7 | API docs públicas generadas | `cargo doc --no-deps` | ⏳ |

### 2.9 Licencia y Legal

| # | Verificación | Acción | Estado |
|---|--------------|--------|--------|
| L-1 | Licencia MIT OR Apache-2.0 | `LICENSE-MIT`, `LICENSE-APACHE` existen | ✅ |
| L-2 | `cargo deny` licenses pass | `cargo deny check licenses` | ⏳ |
| L-3 | No dependencias GPL/viral | `cargo deny check licenses` | ⏳ |
| L-4 | Headers de licencia en fuentes | `cargo check-licenses` / manual | ⏳ |

---

## 3. Roadmap de Implementación

### Fase 0: Preparación (Ya completada)
- [x] Rama `chore/stage-1-release-readiness` creada y sincronizada
- [x] Fix seguridad RUSTSEC-2026-0486 aplicado (rustix 1.1.6)
- [x] Versionado 0.2.0 sincronizado en 4 ubicaciones
- [x] CHANGELOG.md, README.md actualizados
- [x] Core: build, tests, clippy, fmt OK

### Fase 1: Validación Local Completa (Esta semana)

| Día | Tarea | Responsable | Dependencias |
|-----|-------|-------------|--------------|
| 1 | `cargo audit` + `cargo deny` | Dev | Toolchain instalado ✅ |
| 1 | `cargo build --workspace --release` | Dev | ✅ |
| 1 | `cargo bench --workspace -- --no-run` | Dev | ✅ |
| 1 | `cargo doc --workspace --no-deps` | Dev | ✅ |
| 2 | Python: `maturin develop --release` + `pytest tests/python/` | Dev | `uv`, `maturin` |
| 2 | WASM: `wasm-pack build --target nodejs` + `wasm-pack test --node` | Dev | `wasm-pack`, Node.js |
| 2 | WASM: Demo browser build test | Dev | `wasm-pack build --target web` |
| 3 | `cargo publish --dry-run -p jsonlogic-fast` | Dev | crates.io login |
| 3 | `maturin build --release` (wheel) | Dev | `maturin` |
| 3 | `wasm-pack publish --dry-run` | Dev | npm login |

### Fase 2: CI/CD Validation (Push a rama)

| Paso | Acción | Validación |
|------|--------|------------|
| 1 | Push `chore/stage-1-release-readiness` a origin | GitHub Actions CI pasa (fmt, clippy, test, audit, deny) |
| 2 | Revisar logs de CI en Actions | 0 fallos, 0 warnings nuevos |
| 3 | Verificar artifacts de build (opcional) | Binarios/wheel/wasm generados |

### Fase 3: Pre-Release Final (Día de release)

| Paso | Acción | Comando |
|------|--------|---------|
| 1 | Confirmar working tree limpio | `git status` |
| 2 | Tag release | `git tag -a v0.2.0 -m "Release v0.2.0"` |
| 3 | Push tag | `git push origin v0.2.0` |
| 4 | Monitorear `publish-crates.yml` | GitHub Actions → crates.io + GitHub Release |
| 5 | Verificar en crates.io | `https://crates.io/crates/jsonlogic-fast/0.2.0` |
| 6 | Dispatch manual `publish-pypi.yml` | GitHub Actions → PyPI |
| 7 | Verificar en PyPI | `https://pypi.org/project/jsonlogic-fast/0.2.0/` |
| 8 | Verificar npm (WASM) | `npm view jsonlogic-fast-wasm@0.2.0` |
| 9 | Merge a `main` via PR | PR `chore/stage-1-release-readiness` → `main` |
| 10 | Cerrar milestone / etiquetar issues | GitHub |

### Fase 4: Post-Release (Semana siguiente)

| Tarea | Descripción |
|-------|-------------|
| Verificar instalación limpia | `cargo add jsonlogic-fast@0.2.0`, `pip install jsonlogic-fast==0.2.0`, `npm i jsonlogic-fast-wasm@0.2.0` |
| Smoke test en proyecto consumidor | Integrar en un proyecto real |
| Monitorear issues / regressions | GitHub Issues, dependabot alerts |
| Actualizar `main` branch protection | Requerir PR + CI pass |

---

## 4. Comandos de Referencia Rápida

```bash
# === CORE ===
cargo build --workspace --release
cargo test --workspace
cargo clippy --workspace --all-targets -- -D warnings
cargo fmt --all --check
cargo doc --workspace --no-deps
cargo bench --workspace -- --no-run
cargo audit
cargo deny check
cargo publish --dry-run -p jsonlogic-fast

# === PYTHON ===
cd python && uv run --with maturin --with pytest bash -c "maturin develop --release && pytest ../tests/python/test_evaluate.py -v"
# o desde root:
uv run --with maturin --with pytest bash -c "maturin develop --release -m python/Cargo.toml && pytest tests/python/test_evaluate.py -v"
maturin build --release -m python/Cargo.toml  # genera wheel en target/wheels/

# === WASM ===
cd wasm && wasm-pack build --target nodejs --release
cd wasm && wasm-pack test --node --release
cd wasm && wasm-pack build --target web --release  # para demo browser
cd wasm && wasm-pack publish --dry-run

# === VERSION CHECK ===
python3 scripts/check_version.py

# === GIT ===
git tag -a v0.2.0 -m "Release v0.2.0"
git push origin v0.2.0
git push origin chore/stage-1-release-readiness:main  # via PR
```

---

## 5. Criterios de Go/No-Go para Release

| Criterio | Go | No-Go |
|----------|-----|-------|
| `cargo audit` | 0 advisories | ≥1 advisory no mitigado |
| `cargo deny` | Pass | Fail (licencias, fuentes) |
| Tests core | 100% pass | Cualquier fallo |
| Tests Python | 100% pass | Cualquier fallo |
| Tests WASM | 100% pass | Cualquier fallo |
| Clippy | 0 warnings | ≥1 warning |
| Fmt | Clean | Dirty |
| `cargo publish --dry-run` | Success | Error |
| Version check script | Pass | Fail |
| CHANGELOG actualizado | Sí | No |

---

## 6. Riesgos y Mitigaciones

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Linker errors en Windows CI | Media | Alto | CI corre en Ubuntu; validar localmente con VS Build Tools |
| `maturin` / `wasm-pack` version mismatch | Baja | Medio | Pinnear versiones en CI cache / Docker |
| crates.io / PyPI / npm auth failure | Baja | Alto | Verificar OIDC / tokens antes de tag |
| Regression en JSON-Logic compat | Baja | Alto | Suite compatibilidad + proptest obligatoria |
| Breaking change accidental en API pública | Baja | Alto | `cargo public-api` / revisión manual `lib.rs` |
| WASM bundle size regression | Media | Medio | Verificar tamaño `.wasm` en cada release |

---

## 7. Firmas y Aprobaciones

| Rol | Nombre | Firma | Fecha |
|-----|--------|-------|-------|
| Release Manager | | | |
| Security Review | | | |
| QA / Testing | | | |
| Maintainer (Core) | | | |
| Maintainer (Python) | | | |
| Maintainer (WASM) | | | |

---

## 8. Historial de Cambios del Plan

| Versión | Fecha | Autor | Cambios |
|---------|-------|-------|---------|
| 1.0 | 2025-12-14 | Assistant | Creación inicial post-fix seguridad |

---

*Documento vivo — actualizar conforme se ejecuten fases.*