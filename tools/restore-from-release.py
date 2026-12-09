"""Recover ignored models and the Windows Python runtime from the pinned public ZIP."""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import tempfile
import zipfile


RELEASE_URL = "https://github.com/potterLim/mouth-of-truth/releases/download/v0.1.1/MouthOfTruth-windows.zip"
ARCHIVE_SHA256 = "4dbfdafadae366e27488262c0edd8867ddc0472eb709796ba14a818033b5e583"
MODEL_HASHES = {
    "face/yolo26x_rafdb_best.pt": "48e47f019b8214b4c6869af87a3ab8a23fa34a0e891a6d4caf7fd25f7492e35a",
    "voice/best_wav2vec2_iemocap/config.json": "e80a86c0d4e859cd46cc852d4f5864f3de78be8e64f47c1f79b31b687099f5be",
    "voice/best_wav2vec2_iemocap/model.safetensors": "699c55de39fddb538eee49a24afc1008a20bb78918b7a50429b63b59dc62f5c3",
    "voice/best_wav2vec2_iemocap/preprocessor_config.json": "8cdfd65ff4115423185a1512bdae100e2e0cd744f5b322417429944aaafd0827",
}


def sha256(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def require_hash(path: Path, expected: str) -> None:
    if sha256(path) != expected:
        raise ValueError(f"SHA-256 mismatch: {path}")


def safe_destination(root: Path, relative: str) -> Path:
    parts = PurePosixPath(relative).parts
    if not parts or any(part in (".", "..") or ":" in part or "\\" in part for part in parts):
        raise ValueError(f"Unsafe archive path: {relative}")
    if PurePosixPath(relative).is_absolute():
        raise ValueError(f"Absolute archive path: {relative}")
    destination = root.joinpath(*parts)
    if not destination.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Archive path escapes destination: {relative}")
    return destination


def extract_entry(archive: zipfile.ZipFile, entry: zipfile.ZipInfo, destination: Path) -> None:
    if stat.S_ISLNK(entry.external_attr >> 16):
        raise ValueError(f"Archive links are unsupported: {entry.filename}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with archive.open(entry) as source, destination.open("xb") as target:
        shutil.copyfileobj(source, target)


def restore(archive_path: Path, repository: Path, windows_runtime: bool) -> None:
    # Verify the entire published artifact before creating any project files.
    require_hash(archive_path, ARCHIVE_SHA256)
    models = repository / "python-engine" / "models"
    runtime = repository / "python-runtime-windows"
    if windows_runtime and runtime.exists():
        raise FileExistsError(f"Runtime already exists; keep it and omit --windows-runtime: {runtime}")
    for relative, expected in MODEL_HASHES.items():
        destination = safe_destination(models, relative)
        if destination.exists():
            require_hash(destination, expected)

    staging_parent = repository / "artifacts" / "release-recovery"
    staging_parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=staging_parent) as staging_directory:
        staging = Path(staging_directory)
        with zipfile.ZipFile(archive_path) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)):
                raise ValueError("Duplicate archive entries")
            for relative, expected in MODEL_HASHES.items():
                entry = archive.getinfo("MouthOfTruth/python-engine/models/" + relative)
                destination = safe_destination(staging / "models", relative)
                extract_entry(archive, entry, destination)
                require_hash(destination, expected)
            if windows_runtime:
                prefix = "MouthOfTruth/python-runtime/"
                for entry in archive.infolist():
                    if entry.filename.startswith(prefix) and not entry.is_dir():
                        relative = entry.filename[len(prefix):]
                        extract_entry(archive, entry, safe_destination(staging / "runtime", relative))
                if not (staging / "runtime" / "python.exe").is_file():
                    raise ValueError("Windows Python executable is missing from the archive")

        for relative in MODEL_HASHES:
            destination = safe_destination(models, relative)
            if not destination.exists():
                destination.parent.mkdir(parents=True, exist_ok=True)
                os.replace(staging / "models" / relative, destination)
        if windows_runtime:
            (staging / "runtime" / "recovered-release.txt").write_text(
                f"Source: {RELEASE_URL}\nSHA-256: {ARCHIVE_SHA256}\n", encoding="utf-8"
            )
            os.rename(staging / "runtime", runtime)
    print("Restored and verified all four required model files.")
    if windows_runtime:
        print(f"Restored Windows Python runtime: {runtime}")
    print("Unity Asset Store source assets and optional Whisper cache were not restored.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Unmodified v0.1.1 MouthOfTruth-windows.zip")
    parser.add_argument("--windows-runtime", action="store_true", help="Also restore python-runtime-windows on Windows")
    arguments = parser.parse_args()
    if arguments.windows_runtime and os.name != "nt":
        parser.error("The recovered Windows runtime runs only on Windows; omit --windows-runtime on other hosts.")
    restore(arguments.archive.resolve(), Path(__file__).resolve().parents[1], arguments.windows_runtime)


if __name__ == "__main__":
    main()
