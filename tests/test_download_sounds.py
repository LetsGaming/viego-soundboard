import json
import tempfile
import unittest
from pathlib import Path

import download_sounds

OGG = b"OggS" + b"\x00" * 16


class DownloadSoundsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.requested = []

    def tearDown(self):
        self.tmp.cleanup()

    def fetch(self, url):
        self.requested.append(url)
        return OGG

    def run_download(self, manifest, fetch=None):
        return download_sounds.download(manifest, self.root, fetch or self.fetch, pause=0)

    def test_writes_each_file_into_its_folder(self):
        result = self.run_download({"en/kill": ["A_0.ogg"], "music": ["M.ogg"]})
        self.assertEqual((self.root / "en/kill/A_0.ogg").read_bytes(), OGG)
        self.assertEqual((self.root / "music/M.ogg").read_bytes(), OGG)
        self.assertEqual((result.saved, result.skipped, result.failed), (2, 0, []))
        self.assertEqual(self.requested[0], download_sounds.BASE_URL + "A_0.ogg")

    def test_keeps_files_that_exist(self):
        target = self.root / "music/M.ogg"
        target.parent.mkdir(parents=True)
        target.write_bytes(b"OggSmine")
        result = self.run_download({"music": ["M.ogg"]})
        self.assertEqual(target.read_bytes(), b"OggSmine")
        self.assertEqual((result.skipped, self.requested), (1, []))

    def test_rejects_a_response_that_is_not_ogg(self):
        result = self.run_download({"music": ["M.ogg"]}, fetch=lambda url: b"<html>")
        self.assertEqual(result.failed, ["music/M.ogg"])
        self.assertEqual(list(self.root.rglob("*.*")), [])

    def test_continues_after_a_failed_request(self):
        def fetch(url):
            if url.endswith("A_0.ogg"):
                raise OSError("404")
            return OGG

        result = self.run_download({"music": ["A_0.ogg", "B_0.ogg"]}, fetch=fetch)
        self.assertEqual((result.saved, result.failed), (1, ["music/A_0.ogg"]))

    def test_refuses_paths_that_leave_the_sounds_folder(self):
        for manifest in ({"..": ["a.ogg"]}, {"music": ["../a.ogg"]}, {"music": ["a.exe"]}):
            with self.subTest(manifest=manifest), self.assertRaises(ValueError):
                self.run_download(manifest)

    def test_shipped_manifest_is_valid(self):
        manifest = json.loads(download_sounds.MANIFEST.read_text(encoding="utf-8"))
        result = self.run_download(manifest)
        self.assertEqual(result.failed, [])
        self.assertEqual(result.saved, sum(len(names) for names in manifest.values()))


if __name__ == "__main__":
    unittest.main()
