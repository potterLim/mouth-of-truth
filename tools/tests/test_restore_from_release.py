"""Filesystem and artifact-integrity checks for release recovery."""

import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile


SPEC = importlib.util.spec_from_file_location("recovery", Path(__file__).resolve().parents[1] / "restore-from-release.py")
recovery = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(recovery)


class ReleaseRecoveryTests(unittest.TestCase):
    def test_rejects_paths_outside_the_destination(self):
        with tempfile.TemporaryDirectory() as directory:
            for relative in ("../outside", "/outside", "C:/outside", "a\\..\\outside", "a/../../outside"):
                with self.subTest(relative=relative), self.assertRaises(ValueError):
                    recovery.safe_destination(Path(directory), relative)

    def test_corrupt_archive_does_not_create_project_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / "bad.zip"
            archive.write_bytes(b"incomplete download")
            repository = root / "repository"
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                recovery.restore(archive, repository, False)
            self.assertFalse(repository.exists())

    def test_restores_verified_files_and_preserves_existing_content(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / "release.zip"
            source = root / "source"
            source.write_bytes(b"trained model fixture")
            model_hashes = {"face/test.pt": recovery.sha256(source)}
            with zipfile.ZipFile(archive, "w") as bundle:
                bundle.write(source, "MouthOfTruth/python-engine/models/face/test.pt")
                bundle.writestr("MouthOfTruth/python-engine/src/existing.py", "outdated release source")
            repository = root / "repository"
            tracked = repository / "python-engine/src/existing.py"
            tracked.parent.mkdir(parents=True)
            tracked.write_text("current source", encoding="utf-8")
            with patch.object(recovery, "ARCHIVE_SHA256", recovery.sha256(archive)), patch.object(recovery, "MODEL_HASHES", model_hashes):
                recovery.restore(archive, repository, False)
                recovery.restore(archive, repository, False)
                restored = repository / "python-engine/models/face/test.pt"
                self.assertEqual(restored.read_bytes(), source.read_bytes())
                restored.write_bytes(b"local replacement")
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                    recovery.restore(archive, repository, False)
                self.assertEqual(restored.read_bytes(), b"local replacement")
            self.assertEqual(tracked.read_text(encoding="utf-8"), "current source")


if __name__ == "__main__":
    unittest.main()
