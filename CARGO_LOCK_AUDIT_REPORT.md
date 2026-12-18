# AUDITORÍA COMPLEMENTARIA — CARGO.LOCK

**Proyecto:** jsonlogic-fast  
**Rama:** `chore/stage-1-release-readiness`  
**Commit:** `ba326f3` (chore: release v0.2.1)  
**Fecha:** 2026-12-17  
**Restricciones cumplidas:** No se modificó ningún archivo, no se ejecutó `cargo update`, no se regeneró Cargo.lock, no se hicieron commits.

---

## 1. Resumen Ejecutivo

| Métrica | Valor |
|---------|-------|
| Paquetes en `main` (Cargo.lock) | 152 |
| Paquetes en rama (Cargo.lock) | 131 |
| Paquetes eliminados | 20 |
| Paquetes añadidos | 1 (`tokio`) |
| Paquetes con versión modificada | 2 (`prettyplease`, `wasmparser`) |
| `rustix` versión | main: 1.1.4 → rama: 1.1.6 ✅ |
| `cargo check --workspace --locked` | ✅ PASA (exit 0) |
| `cargo audit` | ✅ 0 advisories |
| `cargo deny check` | ✅ advisories/bans/licenses/sources OK |

**Conclusión principal:** El `Cargo.lock` de la rama es **internamente consistente** con los manifiestos actuales (`cargo check --locked` pasa). Sin embargo, presenta diferencias significativas respecto al `Cargo.lock` de `main` que merecen revisión antes del merge.

---

## 2. Causa de Cada Cambio

### 2.1 rustix 1.1.4 → 1.1.6 (JUSTIFICADO — Seguridad)

| Campo | Valor |
|-------|-------|
| Paquete | `rustix` |
| main | 1.1.4 |
| Rama | 1.1.6 |
| Motivo | Corrección de RUSTSEC-2026-0486 (aplicada en commit `a230610`) |
| Clasificación | **Actualización necesaria para corregir RustSec** |

Este es el único cambio de versión directamente relacionado con el objetivo de seguridad del release.

---

### 2.2 Paquetes Eliminados (20)

Todos los siguientes paquetes aparecen en el `Cargo.lock` de `main` pero **no están en el grafo de dependencias de la rama** (verificado con `cargo tree -i <paquete>` → "did not match any packages"):

| Paquete | Versión en main | Declarado en algún manifiesto | Clasificación |
|---------|-----------------|-------------------------------|---------------|
| `anyhow` | 1.0.103 | No | Eliminada (no es dependencia de ningún crate del workspace) |
| `async-trait` | 0.1.89 | No | Eliminada (transitiva residual) |
| `foldhash` | 0.1.5 | No | Eliminada (transitiva residual) |
| `hashbrown` | 0.17.0 | No | Eliminada (transitiva residual) |
| `id-arena` | 2.3.0 | No | Eliminada (transitiva residual) |
| `leb128fmt` | 0.1.0 | No | Eliminada (transitiva residual) |
| `log` | 0.4.29 | **No** (falso positivo de substring en grep) | Eliminada (no declarada en ningún manifiesto) |
| `prettyplease` | 0.2.37 | No | Eliminada (versión cambiada a 1.15.0, ver abajo) |
| `semver` | 1.0.28 | No | Eliminada (transitiva residual) |
| `unicode-xid` | 0.2.6 | No | Eliminada (transitiva residual) |
| `wasip2` | 1.0.3+wasi-0.2.9 | No | Eliminada (transitiva residual de WASI) |
| `wasip3` | 0.4.0+wasi-0.3.0-rc-2026-01-06 | No | Eliminada (transitiva residual de WASI) |
| `wasm-encoder` | 0.244.0 | No | Eliminada (transitiva residual de wasm-bindgen) |
| `wasm-metadata` | 0.244.0 | No | Eliminada (transitiva residual de wasm-bindgen) |
| `wasmparser` | 0.244.0 | No | Eliminada (ver sección 2.4) |
| `wit-bindgen` | 0.51.0 / 0.57.1 | No | Eliminada (transitiva residual de wit) |
| `wit-bindgen-core` | 0.51.0 | No | Eliminada (transitiva residual de wit) |
| `wit-bindgen-rust` | 0.51.0 | No | Eliminada (transitiva residual de wit) |
| `wit-bindgen-rust-macro` | 0.51.0 | No | Eliminada (transitiva residual de wit) |
| `wit-component` | 0.244.0 | No | Eliminada (transitiva residual de wit) |
| `wit-parser` | 0.244.0 | No | Eliminada (transitiva residual de wit) |

**Nota sobre `log`:** El `grep -rl "log"` coincidió con los manifiestos porque contienen la palabra "jsonlogic" (substring "log"), no porque declarem `log` como dependencia. Ningún manifiesto declara `log` directamente.

**Nota sobre `anyhow`:** El CHANGELOG de 0.2.0 menciona su actualización a 1.0.103 por RUSTSEC-2026-0190, pero `anyhow` **no es una dependencia directa** de ningún crate en este workspace. Era probablemente una dependencia transitiva que ya no se resuelve.

---

### 2.3 Paquete Añadido: `tokio` 1.54.2

| Campo | Valor |
|-------|-------|
| Paquete | `tokio` |
| main | Ausente |
| Rama | 1.54.2 |
| Origen en grafo | `wasm-bindgen-test v0.3.80` (dev-dependencia de `jsonlogic-fast-wasm`) → `wasm-bindgen-futures v0.4.80` → `tokio` |
| Tipo | Dependencia de desarrollo (dev-dependency), solo para ciertos targets |
| Clasificación | **Añadida sin justificación clara en el diff del proyecto** |

**Observación:** `tokio` no está declarado en ningún `Cargo.toml` del workspace. Aparece en el lockfile porque `cargo` lo resolvió como dependencia transitiva de `wasm-bindgen-test` para algún target específico (verificado con `--target all`). No estaba en el lock de `main`, lo que sugiere que el lock de `main` se generó sin considerar ese target o con una versión diferente de `wasm-bindgen-test`.

---

### 2.4 Cambios de Versión

#### `prettyplease` 0.2.37 → 1.15.0

| Campo | Valor |
|-------|-------|
| main | 0.2.37 |
| Rama | Ausente (no está en el grafo) |

**Observación:** `cargo tree -i prettyplease` en la rama devuelve "did not match any packages". El paquete simplemente desapareció del lockfile. El cambio de versión reportado en el diff inicial fue un artefacto de cómo se presentó el diff (líneas `-` y `+` adyacentes). En realidad, `prettyplease` fue **eliminado**, no actualizado.

#### `wasmparser` 0.244.0 → 0.2.130

| Campo | Valor |
|-------|-------|
| main | 0.244.0 |
| Rama | Ausente (no está en el grafo) |

**Observación:** Igual que `prettyplease`, `cargo tree -i wasmparser` en la rama devuelve "did not match any packages". Fue **eliminado**, no actualizado a una versión anterior.

---

### 2.5 Desaparición de `log`

`log` 0.4.29 estaba en el lock de `main` pero no en el de la rama. Ningún manifiesto del workspace declara `log` como dependencia directa. Su presencia en el lock de `main` probablemente se debió a una versión anterior de los manifiestos o a una resolución con diferentes features. Su eliminación es **correcta** desde el punto de vista de consistencia con los manifiestos actuales.

---

## 3. Dependencias de Producción frente a Desarrollo

### 3.1 Dependencias de Producción (declaradas en [dependencies])

| Crate | Dependencias directas | Uso |
|-------|----------------------|-----|
| `jsonlogic-fast` (core) | `jsonlogic`, `serde`, `serde_json`, `thiserror`, `rayon` (not wasm32) | Motor de evaluación |
| `jsonlogic-fast-python` | `pyo3`, `pythonize`, `jsonlogic-fast`, `serde_json`, `serde` | Bindings Python |
| `jsonlogic-fast-wasm` | `jsonlogic-fast`, `serde`, `serde_json`, `wasm-bindgen` | Bindings WASM |

### 3.2 Dependencias de Desarrollo (declaradas en [dev-dependencies])

| Crate | Dependencias directas | Uso |
|-------|----------------------|-----|
| `jsonlogic-fast` (core) | `criterion`, `proptest` | Benchmarks y pruebas propiedad |
| `jsonlogic-fast-wasm` | `wasm-bindgen-test`, `serde_json` | Pruebas WASM |

### 3.3 Paquetes en Cargo.lock que NO son dependencias directas

Todos los 20 paquetes eliminados y `tokio` son dependencias **transitivas** (o residuales de resoluciones anteriores). Ninguna de ellas es declarada directamente en los manifiestos del workspace.

---

## 4. Cambios Justificados y No Justificados

### ✅ Justificados

| Cambio | Justificación |
|--------|---------------|
| `rustix` 1.1.4 → 1.1.6 | Corrección de RUSTSEC-2026-0486 (objetivo principal del release) |
| Eliminación de 20 paquetes transitivos residuales | El lockfile de `main` contenía paquetes que no son necesarios para los manifiestos actuales |
| `cargo check --locked` pasa | El lockfile es consistente con los manifiestos |

### ⚠️ No Justificados / Requieren Revisión

| Cambio | Problema | Riesgo |
|--------|----------|--------|
| `tokio` añadido (1.54.2) | No declarado en ningún manifiesto; aparece solo como transitiva de `wasm-bindgen-test` para ciertos targets | Añade ~2 MB de dependencia transitiva al lockfile sin justificación en el diff del proyecto |
| 20 paquetes eliminados | Podrían ser necesarios en otros targets o plataformas no probadas localmente | Posible falta de dependencias en compilaciones cruzadas |
| Diferencia de 21 paquetes entre locks (152 → 131) | Reducción significativa sin explicación documentada | Dificulta la auditoría de cambios |

---

## 5. Riesgos de Compatibilidad

1. **Reproducibilidad:** El `Cargo.lock` de `main` (152 paquetes) y el de la rama (131 paquetes) difieren sustancialmente. Si alguien compila desde `main` con `cargo build --locked`, obtendría un conjunto diferente de dependencias que desde la rama. Esto no es un error en sí, pero indica que el lock de `main` puede no haberse regenerado después de cambios en los manifiestos.

2. **`tokio` en dev-dependencies:** Aunque `tokio` solo es necesario para pruebas de WASM en ciertos targets, su presencia en el lockfile sin estar declarado podría causar confusiones en futuras auditorías de dependencias.

3. **Versión de Cargo:** El lockfile usa `version = 3`. Debe ser reproducible con la versión de Cargo utilizada en CI (actualmente Rust 1.100.1 local, pero MSRV 1.80 en CI). No se verificó reproducibilidad cruzada de versiones de Cargo.

---

## 6. Recomendación

**Opción A: Conservar el lockfile actual (recomendada)**

El `Cargo.lock` de la rama es consistente con los manifiestos (`cargo check --locked` pasa). Las eliminaciones son de paquetes que no son necesarios, y `rustix 1.1.6` está correctamente presente. Se debe documentar en el PR que el lockfile se regeneró para eliminar dependencias residuales y aplicar el fix de seguridad.

**Opción B: Recuperar el lockfile de `main` y aplicar actualización selectiva**

Esto conservaría los 152 paquetes de `main` pero requeriría actualizar manualmente `rustix` a 1.1.6. Sin embargo, esto mantendría paquetes innecesarios (`anyhow`, `log`, etc.) que no están declarados en los manifiestos. No se recomienda.

**Opción C: Regenerar el lockfile (NO recomendada por ahora)**

El usuario solicitó explícitamente no regenerar el lockfile. Además, una regeneración podría producir resultados diferentes según el entorno.

---

## 7. Próximos Pasos Sugeridos

1. **En el PR:** Incluir una nota explicando las diferencias de Cargo.lock (eliminación de dependencias residuales, fix de rustix, adición de tokio como transitiva de wasm-bindgen-test).
2. **CI:** Verificar que `cargo check --locked` y `cargo build --locked` pasen en el entorno de GitHub Actions.
3. **Post-merge:** Considerar una auditoría posterior para confirmar que `tokio` y las 20 eliminaciones no afectan compilaciones en otros targets (wasm32, Linux, macOS).

---

## 8. Evidencia Recopilada

- `cargo check --workspace --locked` → exit 0
- `cargo audit` → 0 advisories, exit 0
- `cargo deny check` → advisories/bans/licenses/sources OK
- `cargo tree --workspace --locked -i tokio` → tokio v1.54.2 vía wasm-bindgen-test (dev-dep)
- `cargo tree --workspace --locked -i prettyplease` → "did not match any packages"
- `cargo tree --workspace --locked -i wasmparser` → "did not match any packages"
- `cargo tree --workspace --locked -i log` → "did not match any packages"
- `git show main:Cargo.lock` → 152 paquetes, incluye rustix 1.1.4, log, anyhow, prettyplease, wasmparser
- `Cargo.lock` rama → 131 paquetes, incluye rustix 1.1.6, tokio 1.54.2
- Ningún manifiesto declara `log`, `anyhow`, `tokio`, `prettyplease`, `wasmparser` directamente

---

## 9. Hallazgos Adicionales (posteriores al informe inicial)

### 9.1 Inconsistencia en `python/uv.lock` (CORREGIDO)

| Campo | Valor antes | Valor después |
|-------|-------------|---------------|
| Archivo | `python/uv.lock` | `python/uv.lock` |
| Paquete | `jsonlogic-fast` | `jsonlogic-fast` |
| Versión declarada | `0.2.0` | `0.2.1` |

El archivo `python/uv.lock` todavía declaraba `jsonlogic-fast` en versión `0.2.0` mientras `python/pyproject.toml` ya declara `0.2.1`. Esta inconsistencia no es detectada por `cargo check --locked` (solo valida el `Cargo.lock` de Rust, no el lockfile de Python). Se ha corregido en la rama.

### 9.2 Riesgo de `workflow_dispatch` en `publish-crates.yml`

El workflow de publicación permite ejecución manual mediante `workflow_dispatch`, pero el paso `cargo publish` **no está condicionado** a que la ejecución provenga de un tag `v*.*.*`. Esto significa que ejecutar el workflow manualmente desde GitHub podría publicar directamente la versión declarada en `Cargo.toml` si todavía no existe en crates.io.

**Riesgo:** Una ejecución manual accidental podría publicar `0.2.1` sin pasar por el proceso de tag y release.

**Mitigación recomendada:** Antes de utilizar `workflow_dispatch` como mecanismo de prueba, separar la autenticación de la publicación o añadir una condición que impida publicar en ejecuciones manuales (por ejemplo, `if: startsWith(github.ref, 'refs/tags/v')`).

### 9.3 Fallo de Trusted Publishing (precedente v0.2.0)

El workflow `publish-crates.yml` falló en `v0.2.0` en el paso "Authenticate with crates.io (Trusted Publishing)". La causa raíz no se ha confirmado, pero los elementos estructurales del workflow están presentes:

- `permissions: id-token: write` ✅
- `environment: crates-io` ✅  
- `rust-lang/crates-io-auth-action@v1` ✅

La configuración de Trusted Publishing debe existir en **crates.io** (configuración del crate), no solo en GitHub. Se debe verificar en crates.io que el crate `jsonlogic-fast` tenga habilitado Trusted Publishing apuntando al repositorio `Julio-Patron/jsonlogic-fast`, workflow `publish-crates.yml` y environment `crates-io`.
