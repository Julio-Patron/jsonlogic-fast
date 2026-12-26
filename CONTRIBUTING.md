# Contributing

Thank you for your interest in contributing to `jsonlogic-fast`!

## Workflow
1. Fork the repo.
2. Ensure you have Rust and `uv` installed.
3. Run `make setup`.
4. Make your changes in a new branch.
5. Run `make ci` and ensure all checks, tests, and linters pass.
6. Open a PR.

## Code Standards
- All Rust code must pass `cargo clippy` without warnings.
- Documentation should be updated if new features are added.
- Please add tests for any new behavior.

## Release process

### Prepare the tag

1. Update the workspace version, the core dependency in both binding manifests, `python/pyproject.toml` and the lockfiles. For PRs touching `core/`, `python/` or `wasm/`, CI compares the version with crates.io.
2. Update `CHANGELOG.md` and write `releases/vX.Y.Z.md`. Use absolute links to the tagged sources so they work in GitHub Releases. Run `python -m unittest discover -s tests/release` with Python 3.11 or newer.
3. Verify the Trusted Publisher settings for this repository. Use `publish-crates.yml` with the `crates.io` environment and `publish-pypi.yml` with `pypi`. Restrict both GitHub environments to release tags in the repository settings.
4. Create an annotated `vX.Y.Z` tag on the reviewed commit. Check that the working tree is clean and that the tag resolves to the intended commit on `main`. To send both refs together, use `git push --atomic origin main refs/tags/vX.Y.Z` with the actual tag.

### What runs

- Pushes to `main` and pull requests run CI. A release tag starts `publish-crates.yml`, which checks membership in `main`, manifest versions, notes and availability on both registries. It runs the reusable CI workflow on the tagged commit before publishing to crates.io via OIDC.
- After publishing, the workflow dispatches `publish-pypi.yml` at the same tag. The Python workflow checks the crate checksum and source commit, builds five ABI3 wheels and one sdist, then verifies the filenames and version before requesting PyPI publication via OIDC.
- `smoke-release.yml` verifies both registries, compares the PyPI downloads with the build artifacts, installs the wheels on five native runners, compiles a fresh Rust consumer and builds the tagged WASM package for Node.js. Only then does the Python workflow create the GitHub Release from the reviewed Markdown.

### Recovery

Inspect the failed job and the registries first. Published packages remain public if a later step fails. Never move a published tag or overwrite an existing distribution.

- If crates.io succeeded and PyPI has no files for this version, rerun the failed dispatch or use `gh workflow run publish-pypi.yml --ref vX.Y.Z`.
- If both registries have the complete release, use **Re-run failed jobs** on the original PyPI run to retry verification and GitHub Release creation without uploading packages again. Investigate missing or mismatched files before proceeding.
- To repeat read-only checks, use `gh workflow run smoke-release.yml --ref vX.Y.Z`. This compares downloads with registry digests. The original automated run also compares them with the build artifacts.

The core MSRV is set by `rust-version` in the workspace and tested by CI. Update both together if dependencies require a newer compiler.
