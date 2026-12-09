"""Run real CPU inference on synthetic inputs, without camera or microphone access."""

from __future__ import annotations

from array import array
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import wave


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
configuration_directory = Path(os.environ.setdefault(
    "YOLO_CONFIG_DIR", str(Path(__file__).resolve().parents[2] / "artifacts" / "yolo")
))
configuration_directory.mkdir(parents=True, exist_ok=True)


def main() -> None:
    import numpy
    import torch

    from mouth_of_truth.face.infer_face import load_face_model, predict_face_crop
    from mouth_of_truth.voice.infer_voice import load_voice_model, predict_voice_file

    torch.set_num_threads(min(4, os.cpu_count() or 1))
    face_model = load_face_model().to("cpu")
    face_result = predict_face_crop(face_model, numpy.zeros((224, 224, 3), dtype=numpy.uint8))
    extractor, voice_model = load_voice_model()
    voice_model.to("cpu")
    with tempfile.TemporaryDirectory(prefix="mouth-of-truth-smoke-") as directory:
        audio_path = Path(directory) / "synthetic.wav"
        samples = array("h", (int(1000 * math.sin(2 * math.pi * 220 * index / 16000)) for index in range(32000)))
        if sys.byteorder != "little":
            samples.byteswap()
        with wave.open(str(audio_path), "wb") as audio:
            audio.setnchannels(1)
            audio.setsampwidth(2)
            audio.setframerate(16000)
            audio.writeframes(samples.tobytes())
        voice_result = predict_voice_file(extractor, voice_model, str(audio_path))

    for name, result, expected_count in (("face", face_result, 7), ("voice", voice_result, 6)):
        probabilities = result["class_probabilities"]
        if len(probabilities) != expected_count or not all(math.isfinite(value) and 0 <= value <= 1 for value in probabilities):
            raise RuntimeError(f"Invalid {name} model probability output")
        if not math.isclose(sum(probabilities), 1.0, abs_tol=0.001):
            raise RuntimeError(f"Unnormalized {name} model output")
    print(json.dumps({"status": "passed", "device": "cpu", "face_classes": 7, "voice_classes": 6,
                      "scope": "Model loading and synthetic inference only; no accuracy or hardware claim."}))


if __name__ == "__main__":
    main()
