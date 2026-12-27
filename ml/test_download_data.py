"""Unit tests for data download verification."""
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import download_data


class DownloadDataTests(unittest.TestCase):
    def test_verify_archive_rejects_wrong_checksum(self):
        with self.assertRaises(ValueError):
            download_data.verify_archive(b"not-a-valid-uci-zip")

    def test_offline_missing_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                download_data.acquire(Path(tmp), offline=True)

    def test_preserve_file_refuses_overwrite_on_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "file.bin"
            p.write_bytes(b"original")
            with self.assertRaises(ValueError):
                download_data.preserve_file(p, b"tampered")


if __name__ == "__main__":
    unittest.main()
