"""Check a tagged release and its public packages. Requires Python 3.11+."""

import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import tarfile
import time
import tomllib
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

PLATFORMS = (
    r"manylinux[0-9_]+_x86_64",
    r"manylinux[0-9_]+_aarch64",
    r"macosx_[0-9_]+_x86_64",
    r"macosx_[0-9_]+_arm64",
    r"win_amd64",
)
CRATE = "https://crates.io/api/v1/crates/jsonlogic-fast/{}"
PYPI = "https://pypi.org/pypi/jsonlogic-fast/{}/json"


class NotReady(Exception):
    """A registry has not finished indexing the release."""


def retry(operation):
    for delay in (2, 4, 8, 16, 32, 60, None):
        try:
            return operation()
        except HTTPError as exc:
            if exc.code not in (404, 408, 429) and exc.code < 500:
                raise
            if delay is None:
                raise
        except (NotReady, URLError, TimeoutError):
            if delay is None:
                raise
        print(f"Waiting {delay}s for the registry", flush=True)
        time.sleep(delay)


def fetch(url):
    request = Request(url, headers={
        "User-Agent": "jsonlogic-fast-release (https://github.com/Julio-Patron/jsonlogic-fast)"
    })
    with urlopen(request, timeout=30) as response:
        return response.read()


def tag_version(ref):
    match = re.fullmatch(r"refs/tags/v([0-9]+\.[0-9]+\.[0-9]+)", ref)
    if not match:
        raise ValueError(f"Expected a vX.Y.Z tag, got {ref!r}")
    return match[1]


def check_tag(version):
    def read(path):
        return tomllib.loads(Path(path).read_text(encoding="utf-8"))

    versions = {
        read("Cargo.toml")["workspace"]["package"]["version"],
        read("python/pyproject.toml")["project"]["version"],
        read("python/Cargo.toml")["dependencies"]["jsonlogic-fast"]["version"],
        read("wasm/Cargo.toml")["dependencies"]["jsonlogic-fast"]["version"],
    }
    if versions != {version}:
        raise ValueError(f"Tag {version} disagrees with manifests {versions}")
    if not Path(f"releases/v{version}.md").read_text(encoding="utf-8").strip():
        raise ValueError("Empty release notes")


def check_available(version):
    for registry in (CRATE, PYPI):
        url = registry.format(version)
        try:
            fetch(url)
        except HTTPError as exc:
            if exc.code == 404:
                continue
            raise
        raise ValueError(f"Already published at {url}")


def check_files(names, version):
    wheels = [name for name in names if name.endswith(".whl")]
    sources = [name for name in names if name.endswith(".tar.gz")]
    print(f"Found {len(wheels)} wheel(s) and {len(sources)} source distribution(s)")
    if len(wheels) != 5 or len(names) != 6 or sources != [f"jsonlogic_fast-{version}.tar.gz"]:
        raise ValueError(f"Expected five wheels and the v{version} sdist, got {sorted(names)}")
    prefix = re.escape(f"jsonlogic_fast-{version}-cp39-abi3-")
    for platform in PLATFORMS:
        # A Linux wheel may advertise multiple compatible manylinux tags.
        pattern = rf"{prefix}{platform}(?:\.{platform})*\.whl"
        if not any(re.fullmatch(pattern, name) for name in wheels):
            raise ValueError(f"Missing v{version} wheel for {platform}")


def build_hashes(version):
    files = list(Path("dist").iterdir())
    check_files([file.name for file in files], version)
    return {file.name: hashlib.sha256(file.read_bytes()).hexdigest() for file in files}


def check_pypi(version, expected):
    metadata = json.loads(fetch(PYPI.format(version)))
    files = metadata["urls"]
    if metadata["info"]["version"] != version or any(file["yanked"] for file in files):
        raise ValueError("Unexpected or yanked PyPI release")
    if len(files) < 6:
        raise NotReady(f"PyPI lists only {len(files)} files")
    check_files([file["filename"] for file in files], version)
    for file in files:
        name = file["filename"]
        digest = file["digests"]["sha256"]
        if expected is not None and expected.get(name) != digest:
            raise ValueError(f"PyPI differs from build for {name}")
        if not file["url"].startswith("https://files.pythonhosted.org/"):
            raise ValueError(f"Unexpected download host for {name}")
        if hashlib.sha256(fetch(file["url"])).hexdigest() != digest:
            raise ValueError(f"Invalid downloaded SHA-256 for {name}")
        print(digest, name)


def check_crate(version, commit):
    entry = json.loads(fetch(CRATE.format(version)))["version"]
    if entry["num"] != version or entry["yanked"]:
        raise ValueError("Unexpected or yanked crate")
    name = f"jsonlogic-fast-{version}"
    data = fetch(f"https://static.crates.io/crates/jsonlogic-fast/{name}.crate")
    digest = hashlib.sha256(data).hexdigest()
    if digest != entry["checksum"]:
        raise ValueError("Invalid crate SHA-256")
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        vcs = json.load(archive.extractfile(f"{name}/.cargo_vcs_info.json"))["git"]
    if vcs["sha1"] != commit or vcs.get("dirty"):
        raise ValueError(f"Published crate does not match clean commit {commit}")
    print(digest, name, commit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=["check-tag", "available", "crate", "dist", "pypi"])
    parser.add_argument("--compare-build", action="store_true")
    args = parser.parse_args()
    version = tag_version(os.environ["GITHUB_REF"])
    if args.check == "check-tag":
        check_tag(version)
    elif args.check == "available":
        check_available(version)
    elif args.check == "crate":
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        retry(lambda: check_crate(version, commit))
    elif args.check == "dist":
        for name, digest in sorted(build_hashes(version).items()):
            print(digest, name)
    else:
        expected = build_hashes(version) if args.compare_build else None
        retry(lambda: check_pypi(version, expected))


if __name__ == "__main__":
    main()
