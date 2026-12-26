"""Offline regression tests for the publication gates."""

import hashlib
import io
import json
import tarfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from scripts import release

VERSION = "0.2.2"
FILES = [
    f"jsonlogic_fast-{VERSION}-cp39-abi3-{platform}.whl"
    for platform in (
        "manylinux2014_x86_64.manylinux_2_17_x86_64",
        "manylinux_2_28_aarch64",
        "macosx_10_12_x86_64",
        "macosx_11_0_arm64",
        "win_amd64",
    )
] + [f"jsonlogic_fast-{VERSION}.tar.gz"]


class ReleaseTests(unittest.TestCase):
    def test_requires_release_tag(self):
        self.assertEqual(release.tag_version("refs/tags/v0.2.2"), VERSION)
        for ref in ("refs/heads/main", "refs/heads/v0.2.2", "refs/tags/v1.2.3-beta"):
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                release.tag_version(ref)

    def test_distributions(self):
        release.check_files(FILES, VERSION)
        invalid = [FILES[:i] + FILES[i + 1:] for i in range(len(FILES))]
        invalid.extend([
            FILES + ["extra.whl"],
            FILES[1:] + [FILES[1]],
            FILES[1:] + [FILES[0].replace(VERSION, "0.2.1")],
            FILES[1:] + [FILES[0].replace("abi3", "cp39")],
            FILES[:-1] + ["wrong-0.2.2.tar.gz"],
        ])
        for files in invalid:
            with self.subTest(files=files), self.assertRaises(ValueError):
                release.check_files(files, VERSION)

    @patch("scripts.release.fetch")
    def test_registry_availability_fails_closed(self, fetch):
        missing = HTTPError("", 404, "missing", {}, None)
        fetch.side_effect = [missing, missing, missing, b"existing"]
        release.check_available(VERSION)
        with self.assertRaises(ValueError):
            release.check_available(VERSION)
        fetch.side_effect = HTTPError("", 503, "unavailable", {}, None)
        with self.assertRaises(HTTPError):
            release.check_available(VERSION)

    @patch("scripts.release.time.sleep")
    def test_retry_propagation_only(self, sleep):
        with patch("scripts.release.fetch", side_effect=[release.NotReady(), b"ok"]) as fetch:
            self.assertEqual(release.retry(lambda: fetch("url")), b"ok")
        with self.assertRaises(ValueError):
            release.retry(lambda: release.tag_version("main"))
        sleep.assert_called_once_with(2)

    @patch("scripts.release.fetch")
    def test_pypi_build_and_download_integrity(self, fetch):
        hashes = {name: hashlib.sha256(name.encode()).hexdigest() for name in FILES}
        urls = [
            dict(filename=name, url=f"https://files.pythonhosted.org/{name}",
                 digests={"sha256": digest}, yanked=False)
            for name, digest in hashes.items()
        ]
        metadata = {"info": {"version": VERSION}, "urls": urls}
        fetch.side_effect = lambda url: (
            json.dumps(metadata) if url.endswith("/json") else url.split("/")[-1].encode()
        )
        release.check_pypi(VERSION, hashes)
        with self.assertRaisesRegex(ValueError, "differs from build"):
            release.check_pypi(VERSION, {**hashes, FILES[0]: "wrong"})
        urls[0]["url"] += ".altered"
        with self.assertRaisesRegex(ValueError, "downloaded SHA-256"):
            release.check_pypi(VERSION, hashes)
        urls[0]["yanked"] = True
        with self.assertRaisesRegex(ValueError, "yanked"):
            release.check_pypi(VERSION, hashes)
        metadata["urls"] = [urls[-1]]
        with self.assertRaises(release.NotReady):
            release.check_pypi(VERSION, hashes)

    @patch("scripts.release.fetch")
    def test_crate_must_match_tag_commit(self, fetch):
        data = io.BytesIO()
        with tarfile.open(fileobj=data, mode="w:gz") as archive:
            info = tarfile.TarInfo(f"jsonlogic-fast-{VERSION}/.cargo_vcs_info.json")
            vcs = b'{"git":{"sha1":"abc"}}'
            info.size = len(vcs)
            archive.addfile(info, io.BytesIO(vcs))
        checksum = hashlib.sha256(data.getvalue()).hexdigest()
        entry = {"num": VERSION, "yanked": False, "checksum": checksum}
        fetch.side_effect = lambda url: (
            data.getvalue() if url.endswith(".crate") else json.dumps({"version": entry})
        )
        release.check_crate(VERSION, "abc")
        with self.assertRaisesRegex(ValueError, "commit"):
            release.check_crate(VERSION, "def")
        entry["checksum"] = "wrong"
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            release.check_crate(VERSION, "abc")
