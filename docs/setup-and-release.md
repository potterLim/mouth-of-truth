# Mouth of Truth 프로젝트 설정과 릴리스 빌드

## 1. 필수 환경

- Unity Editor `6000.4.1f1`
- Git
- Miniforge, Mambaforge, Anaconda 중 하나
- `conda-pack`
- macOS 릴리스 빌드: macOS 환경
- Windows 릴리스 빌드: Windows Build Support, Visual Studio C++ 빌드 도구, Windows SDK
- Leap Motion 입력: Ultraleap Hand Tracking Software, Leap Motion 또는 Ultraleap 호환 장치

## 2. 저장소 열기

```bash
git clone <repository-url>
cd mouth-of-truth
```

Unity Hub에서 아래 폴더를 엽니다.

```text
unity-app
```

저장소 루트를 Unity 프로젝트로 열지 않습니다.

## 3. Python 환경 생성

```bash
conda env create -f python-engine/environment.yml
conda activate mouth-of-truth
python -m compileall -q python-engine/src
PYTHONPATH=python-engine/src python -m unittest discover -s python-engine/tests
```

저장소 전체 품질 게이트:

```bash
tools/run-quality-checks.sh
```

Unity EditMode 테스트까지 로컬에서 실행할 때:

```bash
MOUTH_OF_TRUTH_RUN_UNITY_TESTS=1 \
UNITY_EDITOR_PATH=/Applications/Unity/Hub/Editor/6000.4.1f1/Unity.app/Contents/MacOS/Unity \
  tools/run-quality-checks.sh
```

기존 환경 이름이 `mouth-truth`인 경우에도 패키징 스크립트가 인식합니다. 다른 환경 이름을 사용하려면:

```bash
export MOUTH_OF_TRUTH_CONDA_ENV="<conda-env-name>"
```

Windows에서 Unity EditMode 테스트를 실행할 때:

```powershell
.\tools\run-unity-editmode-tests.ps1 -UnityEditorPath 'C:\Program Files\Unity\Hub\Editor\6000.4.1f1\Editor\Unity.exe'
```

결과 XML과 로그는 `artifacts/unity-tests/`에 저장합니다. 실행 실패, 결과 누락, 테스트 0건 또는 실패가 있으면 스크립트도 실패로 끝납니다. 이 테스트는 모델과 Asset Store 환경 자산 없이도 게임 로직을 검증할 수 있습니다.

## 4. 모델 파일 복원

모델 파일은 Git에 포함하지 않습니다. `mouth-of-truth-models-required.tar.gz` 묶음 파일을 받은 뒤 저장소 루트에서 복원합니다.

```bash
tools/restore-model-assets.sh <path-to>/mouth-of-truth-models-required.tar.gz
```

Windows PowerShell:

```powershell
.\tools\restore-model-assets.ps1 -ModelBundlePath <path-to>\mouth-of-truth-models-required.tar.gz
```

복원 후 구조:

```text
python-engine/models/face/yolo26x_rafdb_best.pt
python-engine/models/voice/best_wav2vec2_iemocap/config.json
python-engine/models/voice/best_wav2vec2_iemocap/model.safetensors
python-engine/models/voice/best_wav2vec2_iemocap/preprocessor_config.json
```

필수 모델 SHA-256:

```text
48e47f019b8214b4c6869af87a3ab8a23fa34a0e891a6d4caf7fd25f7492e35a  python-engine/models/face/yolo26x_rafdb_best.pt
e80a86c0d4e859cd46cc852d4f5864f3de78be8e64f47c1f79b31b687099f5be  python-engine/models/voice/best_wav2vec2_iemocap/config.json
699c55de39fddb538eee49a24afc1008a20bb78918b7a50429b63b59dc62f5c3  python-engine/models/voice/best_wav2vec2_iemocap/model.safetensors
8cdfd65ff4115423185a1512bdae100e2e0cd744f5b322417429944aaafd0827  python-engine/models/voice/best_wav2vec2_iemocap/preprocessor_config.json
```

검증 명령:

```bash
shasum -a 256 \
  python-engine/models/face/yolo26x_rafdb_best.pt \
  python-engine/models/voice/best_wav2vec2_iemocap/config.json \
  python-engine/models/voice/best_wav2vec2_iemocap/model.safetensors \
  python-engine/models/voice/best_wav2vec2_iemocap/preprocessor_config.json
```

macOS와 Windows 릴리스 빌드는 위 필수 모델의 존재 여부와 SHA-256을 자동으로 확인합니다. 필수 파일이 없거나 검사값이 다르면 빌드가 중단됩니다.

### 원본 PC가 없을 때 공개 배포본에서 복구

학습된 필수 모델 4개와 Windows Python 실행 환경은 [v0.1.1 Windows ZIP](https://github.com/potterLim/mouth-of-truth/releases/download/v0.1.1/MouthOfTruth-windows.zip)에도 들어 있습니다. 모델을 다시 학습하거나 원본 데이터셋을 준비할 필요는 없습니다.

1. 공개 ZIP을 작업 폴더 밖에 내려받습니다. 압축을 풀거나 내용을 바꾸지 않습니다.
2. Python 3.11 이상에서 아래 명령을 실행합니다. Windows 런타임 복구 옵션은 Windows에서만 사용할 수 있습니다.

```powershell
python tools/restore-from-release.py 'C:\Downloads\MouthOfTruth-windows.zip' --windows-runtime
```

스크립트는 ZIP 전체의 SHA-256 `4dbfdafadae366e27488262c0edd8867ddc0472eb709796ba14a818033b5e583`과 필수 모델별 검사값을 확인한 뒤 `python-engine/models/`와 `python-runtime-windows/`에 복원합니다. 현재 소스나 문서는 배포본의 옛 파일로 덮어쓰지 않습니다. 다른 내용의 로컬 모델이나 이미 있는 런타임을 발견하면 중단합니다. 모델만 복원하거나 macOS/Linux에서 실행할 때는 `--windows-runtime`을 생략합니다. 모델만 복원하는 명령은 검사값이 일치하는 기존 모델을 유지하며 다시 실행할 수 있습니다.

복원한 Windows 실행 환경으로 확인:

```powershell
& .\python-runtime-windows\python.exe -m compileall -q python-engine/src
$env:PYTHONPATH = (Join-Path (Get-Location) 'python-engine\src')
& .\python-runtime-windows\python.exe -m unittest discover -s python-engine/tests -v
& .\python-runtime-windows\python.exe python-engine/scripts/verify_model_runtime.py
```

마지막 명령은 네트워크 모델 다운로드를 끄고 얼굴 모델과 음성 모델을 실제로 로드해 합성 이미지·음성의 CPU 추론을 수행합니다. 카메라·마이크를 사용하지 않으며, 판정 정확도나 현장 장비 검증을 의미하지 않습니다. 복원한 Windows 런타임은 Windows 릴리스 빌드에서 자동 인식하므로 conda 환경을 새로 패키징하지 않아도 됩니다.

Windows Unity Editor의 Python 브리지도 복원한 `python-runtime-windows/python.exe`를 자동으로 찾습니다. 명시한 `MOUTH_OF_TRUTH_PYTHON`과 기존 `python-runtime/` 실행 환경이 있으면 그 설정을 먼저 사용합니다.

복구 범위의 한계:

- Asset Store의 Dungeon Modular Pack, Persian Carpets URP 원본은 ZIP에 없습니다. [자산 복원 절차](../THIRD_PARTY_ASSETS.md#unity-asset-store-환경-자산)에 따라 보유 계정에서 다시 가져옵니다. 기존 `Main.unity`만 있어도 원본 mesh/material이 없으면 동일한 3D 장면을 재빌드할 수 없습니다. 릴리스 빌드는 이 상태를 검사해 기존 배포 폴더를 지우기 전에 중단합니다.
- 선택 Whisper 캐시와 macOS Python 런타임은 이 복구 도구의 대상이 아닙니다. macOS 재빌드는 macOS에서 별도로 검증합니다.
- 로컬 Unity 실행은 Unity Hub에 활성화된 해당 PC의 라이선스를 사용합니다. 이 복구 작업에는 GitHub secrets나 Unity 계정 비밀번호가 필요하지 않습니다. 로컬 실행 성공이 GitHub Actions의 Unity 인증 설정을 대신하지는 않습니다.

복원한 대용량 파일은 기존 `.gitignore` 대상이며 공개 Git에 추가하지 않습니다.

### 복구 검증 기록 (2026-12-10)

원본 개발 PC 없이 공개 Windows 배포본과 이 저장소로 아래 항목을 확인했습니다.

| 검사 | 결과 |
| --- | --- |
| 공개 v0.1.1 Windows ZIP 무결성 | 공개 SHA-256과 일치 |
| 필수 모델 복원 | 4개 파일의 SHA-256 모두 일치 |
| 복원한 Windows Python 환경 | 소스 컴파일, 기존 테스트 16개, 얼굴·음성 모델의 오프라인 CPU 추론 통과 |
| 복구 도구 보호 동작 | 손상된 ZIP 거부, 경로 이탈 차단, 기존 소스·다른 모델 보존 테스트 3개 통과 |
| Unity `6000.4.1f1 (8535861f39e1)` | Windows EditMode 테스트 19개 통과, 실패·건너뜀 0개 |
| 누락 자산이 있는 릴리스 빌드 | Dungeon Modular Pack 누락을 명시하고 중단, 기존 배포 폴더의 검사 파일 보존 확인 |
| Asset Store 원본 복원 | 보유 계정에서 Dungeon Modular Pack·Persiang Carpets URP `1.0`을 다시 받아 폴더와 `.meta` 복원 |
| 기존 장면 참조 | 참조 GUID 28개 모두 해결, 샘플에서 끊겨 있던 Volume Profile은 저장소의 빈 기본 프로필로 연결 |
| 새 Windows 배포본 | `StandaloneWindows64` 빌드 성공, ZIP 29,916개 항목의 CRC 검사 통과 |
| 배포된 Python 환경 | 배포 폴더의 `python-runtime/python.exe`로 얼굴·음성 모델의 오프라인 CPU 추론 통과 |
| CI용 비공개 자산 묶음 | 482개 항목, 필수 모델 4개 검사값과 환경 폴더·루트 `.meta` 2쌍 확인 |

장면 배치와 표시 자산, 패키지 버전은 유지했습니다. 새 Windows ZIP은 907,339,608바이트이며 SHA-256은 `b102178b5e60758953656b1c1b6e36f827fff28fd0cac4a26d65a46ac4a61a5e`입니다. 필수 얼굴·음성 모델을 포함하며 선택 Whisper 캐시는 이 빌드에 포함하지 않았습니다.

이 기록은 현재 PC의 Unity Hub 라이선스로 수행한 로컬 Windows 검증입니다. GitHub Actions Unity 자동 릴리스, macOS 재빌드와 실제 손 입력·카메라·마이크를 연결한 플레이 검증은 별도 대상입니다. 검증한 Windows ZIP과 SHA-256 파일은 [v0.1.2 릴리스](https://github.com/potterLim/mouth-of-truth/releases/tag/v0.1.2)에 배포하며, macOS는 기존 v0.1.1을 사용합니다. CI용 비공개 자산 묶음은 공개 릴리스에 첨부하지 않습니다.

로컬 모델 파일로 묶음 파일을 만들 때:

```bash
tools/package-model-assets.sh
```

생성 위치:

```text
dist/model-assets/mouth-of-truth-models-required.tar.gz
dist/model-assets/mouth-of-truth-models-required.tar.gz.sha256
```

Whisper 캐시까지 함께 배포할 때:

```bash
MOUTH_OF_TRUTH_INCLUDE_WHISPER_CACHE=1 tools/package-model-assets.sh
```

추가 생성 위치:

```text
dist/model-assets/mouth-of-truth-models-whisper-cache.tar.gz
dist/model-assets/mouth-of-truth-models-whisper-cache.tar.gz.sha256
```

Whisper 전사를 사용할 때만 아래 캐시를 배치합니다.

```text
python-engine/models/whisper/models--openai--whisper-tiny/
```

모델을 다른 위치에 둘 경우:

```bash
export MOUTH_OF_TRUTH_MODELS_ROOT="/path/to/model-root"
```

`MOUTH_OF_TRUTH_MODELS_ROOT` 아래에도 같은 구조를 둡니다.

```text
face/yolo26x_rafdb_best.pt
voice/best_wav2vec2_iemocap/
whisper/models--openai--whisper-tiny/
```

## 5. 모델 자산

데이터셋 신청, 레이블 매핑, 학습 산출물 기준은 아래 문서에 정리되어 있습니다.

```text
docs/model-training-and-datasets.md
```

얼굴 모델:

- 사용 데이터: RAF-DB
- 데이터셋 신청: `https://www.whdeng.cn/RAF/model1.html`
- 학습 방식: Ultralytics YOLO 분류 모델 학습
- 출력: 얼굴 표정 class별 확률
- 산출물: `yolo26x_rafdb_best.pt`
- 로더: `python-engine/src/mouth_of_truth/face/infer_face.py`
- 점수 규칙: `python-engine/src/mouth_of_truth/face/face_score_logic.py`

음성 모델:

- 사용 데이터: IEMOCAP
- 데이터셋 신청: `https://sail.usc.edu/iemocap/`
- 학습 방식: wav2vec2-base 음성 분류 파인튜닝
- 레이블: `ang`, `hap`, `exc`, `neu`, `sad`, `fru`
- 산출물: `best_wav2vec2_iemocap/`
- 로더: `python-engine/src/mouth_of_truth/voice/infer_voice.py`
- 점수 규칙: `python-engine/src/mouth_of_truth/voice/voice_score_logic.py`

Whisper:

- 모델: `openai/whisper-tiny`
- 다운로드: `https://huggingface.co/openai/whisper-tiny`
- 용도: 답변 전사 텍스트가 비어 있을 때 선택 전사
- 산출물: Hugging Face 캐시
- 로더: `python-engine/src/mouth_of_truth/speech/whisper_transcriber.py`

## 6. 모델 교체

배포본은 학습된 모델 산출물을 기준으로 실행됩니다. 원본 데이터셋은 모델 출처 확인과 새 모델 학습에만 필요합니다. 프로젝트 실행에는 필요하지 않습니다.

얼굴 모델을 교체할 때:

- `python-engine/models/face/yolo26x_rafdb_best.pt` 위치에 Ultralytics YOLO 분류 체크포인트를 둡니다.
- `python-engine/src/mouth_of_truth/face/face_score_logic.py`가 기대하는 레이블과 점수 매핑을 맞춥니다.

음성 모델을 교체할 때:

- `python-engine/models/voice/best_wav2vec2_iemocap/` 위치에 Hugging Face `AutoModelForAudioClassification` 호환 모델 디렉터리를 둡니다.
- `config.json`, `model.safetensors`, `preprocessor_config.json`을 포함합니다.
- 레이블은 `ang`, `hap`, `exc`, `neu`, `sad`, `fru` 체계를 유지하거나 `python-engine/src/mouth_of_truth/voice/voice_score_logic.py`를 함께 수정합니다.

Whisper 모델을 교체할 때:

- `python-engine/src/mouth_of_truth/speech/whisper_transcriber.py`의 `WHISPER_MODEL_NAME`을 바꿉니다.
- 오프라인 배포본에는 변경한 모델의 Hugging Face 캐시를 함께 포함합니다.

## 7. 대용량 파일 관리

Git에 포함하지 않는 항목:

- 모델 바이너리
- Whisper 캐시
- Unity Asset Store 원본 자산
- `python-runtime/`
- `python-runtime-windows/`
- `dist/`
- `bridge/*.json`
- `python-engine/data/session-workspace/*`
- Unity `Library/`, `Temp/`, `Obj/`, `Logs/`, `UserSettings/`

GitHub의 일반 Git 저장소는 100 MiB를 초과하는 단일 파일 push를 차단합니다. 모델 묶음 파일은 GitHub Release asset, 별도 모델 저장소, 사내 저장소 또는 다른 외부 저장소로 관리합니다.

공식 참고:

```text
https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github
```

## 8. Ultraleap 설치

현재 프로젝트 패키지:

```text
unity-app/Packages/com.ultraleap.tracking
com.ultraleap.tracking 7.3.0
unity-app/Packages/manifest.json: "com.ultraleap.tracking": "file:com.ultraleap.tracking"
```

저장소를 정상적으로 받았다면 Unity 패키지가 프로젝트 안에 포함되어 있으므로 Unity Package Manager에서 추가 설치가 필요하지 않습니다.

패키지가 빠진 상태를 복원할 때:

1. `https://github.com/ultraleap/UnityPlugin/releases/latest`에서 Unity Release `7.3.0`을 받습니다.
2. `com.ultraleap.tracking` UPM 패키지를 `unity-app/Packages/com.ultraleap.tracking`에 배치합니다.
3. `unity-app/Packages/com.ultraleap.tracking/package.json`의 `name`과 `version`을 확인합니다.

```text
"name": "com.ultraleap.tracking"
"version": "7.3.0"
```

OpenUPM에서 설치할 때:

1. Unity에서 `Edit > Project Settings > Package Manager`를 엽니다.
2. Scoped Registry를 추가합니다.
   - Name: `Ultraleap`
   - URL: `https://package.openupm.com`
   - Scope: `com.ultraleap`
3. `Window > Package Manager`를 엽니다.
4. `My Registries`에서 `com.ultraleap.tracking`을 설치합니다.
5. 프로젝트와 같은 구성을 맞출 때는 `7.3.0`을 사용합니다.
6. OpenUPM 목록에 `7.3.0`이 없으면 GitHub 릴리스 방식으로 복원합니다.

공식 경로:

```text
https://leap2.ultraleap.com/
https://support.ultraleap.com/hc/en-us/articles/360004324078-How-do-I-set-up-my-Leap-Motion-Controller-2-Ultraleap-Stereo-IR-170-3Di-or-Leap-Motion-Controller
https://github.com/ultraleap/UnityPlugin/releases/latest
https://github.com/ultraleap/UnityPlugin
https://openupm.com/packages/com.ultraleap.tracking/
https://docs.ultraleap.com/xr-and-tabletop/xr/unity/
```

Leap Motion 입력 장비에는 Ultraleap Hand Tracking Software를 설치하고 트래킹 서비스를 실행합니다. `leap2.ultraleap.com`에서 보유한 카메라와 운영체제를 선택한 뒤 Hand Tracking Software를 내려받습니다. 설치 후 Ultraleap Control Panel 또는 시각화 도구에서 손 트래킹이 보이는지 확인합니다.

## 9. 서드파티 환경 자산

필요한 Unity Asset Store 자산은 Git에 포함하지 않습니다. 각 개발자는 본인 라이선스 계정으로 내려받아 지정 경로에 가져옵니다.

- Dungeon Modular Pack
- Persian Carpets URP

복원 경로:

```text
unity-app/Assets/ThirdParty/Environment/DungeonModularPack
unity-app/Assets/ThirdParty/Environment/PersianCarpetUrp
```

`BuildMainSceneEditor`는 Dungeon Modular Pack의 DemoScene과 prefab을 원본으로 사용합니다.

```text
unity-app/Assets/Editor/BuildMainSceneEditor.cs
```

자세한 포함/복원 기준:

```text
THIRD_PARTY_ASSETS.md
```

런타임 이미지는 아래 경로에서 로드됩니다.

```text
unity-app/Assets/StreamingAssets/art
```

런타임 음성은 아래 경로에서 로드됩니다.

```text
unity-app/Assets/StreamingAssets/audio
```

## 10. 실행 모드

기본 분석 모드는 `auto`입니다. Python 브리지가 있으면 Python 분석을 사용합니다. 브리지가 없으면 deterministic 분석을 사용합니다.

```bash
export MOUTH_OF_TRUTH_ANALYSIS_MODE=auto
```

Python 브리지 사용:

```bash
export MOUTH_OF_TRUTH_ANALYSIS_MODE=python
```

Unity 결정적 대체 판정 사용:

```bash
export MOUTH_OF_TRUTH_ANALYSIS_MODE=deterministic
```

분석 실행 중 실패 정책은 기본적으로 `fail-fast`입니다. 출시 환경에서 Python 분석 오류가 deterministic 결과로 조용히 바뀌지 않도록 하기 위한 설정입니다.

```bash
export MOUTH_OF_TRUTH_ANALYSIS_FAILURE_POLICY=fail-fast
```

개발/리허설 환경에서 Python 분석 실패 시 deterministic 분석으로 대체해야 할 때만 아래처럼 명시합니다.

```bash
export MOUTH_OF_TRUTH_ANALYSIS_FAILURE_POLICY=deterministic
```

Whisper 전사 활성화:

```bash
export MOUTH_OF_TRUTH_ENABLE_TRANSCRIPTION=1
```

음성 분석은 기본적으로 응답 속도를 우선하는 빠른 음향 요약을 사용합니다. 학습된 wav2vec2 음성 모델을 사용할 때:

```bash
export MOUTH_OF_TRUTH_USE_TRAINED_VOICE_MODEL=1
```

분석 모드 설정이 없으면 Unity는 Python 브리지 실행 파일과 Python module root를 찾고, 찾지 못하면 deterministic 판정을 사용합니다.

## 11. 판정 해석과 한계

`TRUE`, `FALSE`, `UNCERTAIN`은 인터랙티브 설치 경험을 위한 게임 판정입니다. 얼굴 표정과 음성 신호를 사용하지만 실제 거짓말 탐지, 신뢰도 평가, 채용/심사, 의사결정 근거로 사용하지 않습니다.

운영 전 확인 대상:

- 참가자에게 카메라/마이크 수집 목적을 안내하고 동의를 받습니다.
- 조명, 카메라 각도, 마이크 품질, 주변 소음에 따라 얼굴/음성 신호 품질을 다시 확인합니다.
- 얼굴/음성 모델과 기준값은 현재 설치 경험에 맞춘 정책값입니다. 데이터셋 일반화 성능이나 과학적 lie-detection 정확도를 보증하지 않습니다.
- `MOUTH_OF_TRUTH_ANALYSIS_MODE=deterministic`은 Python 브리지가 없을 때 쓰는 개발/시연용 대체 경로입니다. 실제 모델 판정 품질을 대표하지 않습니다.

지연 시간을 줄이기 위한 현재 구현:

- Python persistent worker가 얼굴 모델을 미리 로드합니다.
- 얼굴 분석은 대표 프레임 최대 3개를 샘플링합니다. 현재 정책은 첫 유효 얼굴 인식 1개만으로 세션 요약을 만듭니다.
- 음성 분석은 기본적으로 빠른 음향 요약을 사용합니다. 학습된 wav2vec2 모델은 `MOUTH_OF_TRUTH_USE_TRAINED_VOICE_MODEL=1`일 때만 사용합니다.
- Unity 브리지는 persistent worker가 실패하면 일회성 Python 프로세스를 사용합니다. 일회성 프로세스도 실패하면 기본 정책은 `fail-fast`이며, `MOUTH_OF_TRUTH_ANALYSIS_FAILURE_POLICY=deterministic`일 때만 결정적 대체 판정으로 내려갑니다.

## 12. 판정 정책

최종 판정 경로:

```text
python-engine/src/mouth_of_truth/fusion/judgment_policy.py
python-engine/src/mouth_of_truth/fusion/multimodal_fusion.py
python-engine/src/mouth_of_truth/fusion/verdict_policy.py
```

`UNCERTAIN` 조건:

- `MIN_FACE_RECOGNITIONS_FOR_JUDGMENT = 1`
- `MIN_VOICE_SEGMENTS_FOR_JUDGMENT = 1`
- 얼굴 요약 `dominant_label`이 `N/A`
- 음성 요약 `dominant_label`이 `N/A`

점수 결합:

- `FACE_WEIGHT = 0.80`
- `VOICE_WEIGHT = 0.20`
- `final_score = face_score * FACE_WEIGHT + voice_score * VOICE_WEIGHT`

`TRUE` / `FALSE` 기준:

- `MULTIMODAL_FALSE_PIVOT_SCORE = 33.0`
- `final_score < 33.0`: `TRUE`
- `final_score >= 33.0`: `FALSE`

Unity 대체 판정:

```text
unity-app/Assets/Scripts/Game/Analysis/DeterministicAnswerAnalysisClient.cs
```

대체 판정은 Python 브리지가 없을 때 사용하는 보조 경로입니다. 얼굴 프레임 수와 음성 segment 수가 부족하면 `UNCERTAIN`을 반환합니다. 충분하면 질문 ID와 답변 전사 텍스트에서 계산한 검사값으로 `TRUE` / `FALSE`를 반환합니다.

## 13. 질문과 질문 음성

질문 풀:

```text
unity-app/Assets/StreamingAssets/questions/question_pool.json
```

질문 음성:

```text
unity-app/Assets/StreamingAssets/audio/questions/Q0001.wav
unity-app/Assets/StreamingAssets/audio/questions/Q0002.wav
...
unity-app/Assets/StreamingAssets/audio/questions/Q0012.wav
```

질문 추가:

1. `question_pool.json`에 새 `id`를 추가합니다.
2. 같은 `id`의 WAV 파일을 `audio/questions/`에 추가합니다.

질문 비활성화:

```json
"enabled": false
```

## 14. 릴리스 빌드

GitHub Release에는 검증된 실행 묶음만 올립니다. macOS에서 만든 배포본은 macOS용 Python 런타임을 포함하므로 macOS 배포본으로만 사용합니다. Windows 배포본은 Windows에서 패키징한 런타임을 사용해 별도로 만들며, 최종 배포본 내부에는 공통 이름인 `python-runtime/`으로 포함됩니다.

### GitHub Actions 릴리스 workflow

일반 코드 검증은 `.github/workflows/verify.yml`에서 push와 pull request마다 별도로 실행합니다. Windows와 Linux의 Python 3.11에서 소스 컴파일과 기존 단위 테스트를 실행하며, 모델 파일·Unity 라이선스·장비가 필요하지 않습니다. 이 결과는 실제 모델 추론, Unity 빌드 또는 장비 플레이의 검증 결과와 구분합니다.

`.github/workflows/release.yml`은 수동 실행하는 draft release workflow입니다. 공개 Git에는 모델과 Unity Asset Store 자산을 넣지 않으므로 실행 전에 아래 secrets를 먼저 설정해야 합니다.

필수 입력이 없으면 빌드를 시작하지 않고 실행의 Summary에 누락된 항목 이름을 표시합니다. secret 값은 출력하지 않습니다. 필수 입력 검사를 통과해도 자산 복원, OS별 테스트와 빌드가 모두 성공해야 draft release를 만들 수 있습니다.

흐름:

1. GitHub Actions에서 Release workflow를 수동 실행하고 `v0.1.1` 같은 tag 이름을 입력합니다.
2. workflow가 tag 형식, 원격 tag 존재 여부, 기존 release 존재 여부, 필수 secrets를 먼저 검증합니다.
3. GitHub Actions가 macOS와 Windows job을 실행하고 입력한 tag를 checkout합니다.
4. 각 job이 비공개 asset bundle을 복원합니다.
5. Python 소스 컴파일 검사와 unit test를 실행한 뒤 Python 런타임을 OS별로 패키징합니다.
6. Unity EditMode 테스트를 실행하고 결과 XML을 artifact로 남깁니다.
7. Unity release build를 실행합니다.
8. `MouthOfTruth-macos.zip`, `MouthOfTruth-windows.zip`과 checksum을 artifact로 모읍니다.
9. draft GitHub Release를 만들고 asset을 업로드합니다.
10. GitHub에서 release note와 asset을 확인한 뒤 publish합니다.

필요한 GitHub Actions secrets:

```text
UNITY_LICENSE
UNITY_EMAIL
UNITY_PASSWORD
MOUTH_OF_TRUTH_CI_ASSET_BUNDLE_URL
MOUTH_OF_TRUTH_CI_ASSET_BUNDLE_TOKEN   # optional
```

`MOUTH_OF_TRUTH_CI_ASSET_BUNDLE_URL`은 공개 Git에 넣지 않는 실행 자산을 담은 tarball URL입니다. 이 묶음에는 아래 항목이 들어갑니다.

```text
python-engine/models/face/yolo26x_rafdb_best.pt
python-engine/models/voice/best_wav2vec2_iemocap/
python-engine/models/whisper/models--openai--whisper-tiny/   # optional
unity-app/Assets/ThirdParty/Environment/DungeonModularPack/
unity-app/Assets/ThirdParty/Environment/DungeonModularPack.meta
unity-app/Assets/ThirdParty/Environment/PersianCarpetUrp/
unity-app/Assets/ThirdParty/Environment/PersianCarpetUrp.meta
```

로컬에서 CI용 asset bundle을 만들 때:

```bash
tools/package-ci-release-assets.sh
```

Windows PowerShell:

```powershell
.\tools\package-ci-release-assets.ps1
```

생성 위치:

```text
dist/ci-assets/mouth-of-truth-ci-assets.tar.gz
dist/ci-assets/mouth-of-truth-ci-assets.tar.gz.sha256
```

이 파일은 모델과 Unity Asset Store 원본 자산을 포함하므로 Git에 commit하거나 public release asset으로 올리지 않습니다. 사내 저장소, private object storage, 만료 시간이 있는 pre-signed URL 같은 비공개 경로에 둡니다.

GitHub private repository의 release asset을 비공개 경로로 사용할 수도 있습니다. 이 경우 `MOUTH_OF_TRUTH_CI_ASSET_BUNDLE_URL`에는 release asset API URL을 넣고 `MOUTH_OF_TRUTH_CI_ASSET_BUNDLE_TOKEN`에는 해당 private repository를 읽을 수 있는 최소 권한 토큰을 넣습니다. workflow는 `Accept: application/octet-stream` 헤더를 사용해 private GitHub release asset 다운로드를 지원합니다.

GitHub release asset API URL 형식:

```text
https://api.github.com/repos/<owner>/<private-asset-repository>/releases/assets/<asset-id>
```

릴리스 tag 이름은 GitHub Actions의 Release workflow 수동 실행 입력값으로 전달합니다. 현재 workflow에는 tag push 트리거가 없으므로 `git push origin v0.1.1`만으로 릴리스가 시작되지 않습니다.

이미 있는 tag나 release가 아니라 새 tag 이름을 입력합니다. workflow는 release를 draft로 만들며 최종 publish는 GitHub Releases 화면에서 수동으로 합니다.

현재 공개된 v0.1.1은 로컬 Unity 빌드로 제작한 배포본입니다. 수행한 검사와 ZIP 검사값은 [v0.1.1 릴리스 노트](https://github.com/potterLim/mouth-of-truth/releases/tag/v0.1.1)에 기록되어 있습니다. 새 자동 빌드는 기존 배포본을 유지한 채 별도의 새 tag로 검증합니다. 실제 실행과 손 입력·마이크·카메라 확인 결과는 대상 OS별로 기록합니다.

### 로컬 릴리스 빌드

릴리스 빌드는 아래 항목을 배포물에 포함하고 필수 파일과 모델 검사값을 검증합니다.

```text
python-engine/src/
python-engine/scripts/
python-engine/models/
python-engine/requirements.txt
python-engine/environment.yml
python-runtime/
bridge/
```

Windows 로컬 빌드의 입력 런타임은 `python-runtime-windows/`에서 만들지만, 배포본 내부에는 `python-runtime/` 이름으로 복사됩니다.

macOS:

```bash
conda activate mouth-of-truth
python-engine/scripts/package_python_runtime.sh

UNITY_EDITOR_PATH="<unity-editor-executable>" \
./tools/build-macos-release.sh
```

Windows:

```powershell
conda activate mouth-of-truth
.\python-engine\scripts\package_python_runtime.ps1

$env:UNITY_EDITOR_PATH="<unity-editor-executable>"
.\tools\build-windows-release.ps1
```

결과물:

```text
dist/macos/MouthOfTruth/
dist/macos/MouthOfTruth-macos.zip
dist/windows/MouthOfTruth/
dist/windows/MouthOfTruth-windows.zip
```

Release asset으로 올릴 때는 zip 파일과 SHA-256 검사값을 함께 기록합니다.

```bash
shasum -a 256 dist/macos/MouthOfTruth-macos.zip
```

Windows:

```powershell
Get-FileHash .\dist\windows\MouthOfTruth-windows.zip -Algorithm SHA256
```

macOS 첫 실행에서 보안 확인으로 실행이 막히면 Finder에서 앱 또는 `Run Mouth of Truth.command`를 우클릭한 뒤 `Open`으로 실행합니다. 카메라와 마이크 권한 요청은 허용해야 얼굴/음성 분석 경로가 동작합니다.

Windows 배포본을 검증할 때는 Windows PC에서 Ultraleap Hand Tracking Software, 카메라, 마이크 권한, `Run Mouth of Truth.bat` 실행을 확인합니다. macOS에서 만든 Python 런타임을 Windows 배포본에 넣지 않습니다.

## 15. 공개 전 확인

```bash
git status --short
python -m compileall -q python-engine/src
PYTHONPATH=python-engine/src python -m unittest discover -s python-engine/tests
dotnet build unity-app/MouthOfTruth.Game.csproj /m:1
dotnet build unity-app/Assembly-CSharp-Editor.csproj /m:1
dotnet build unity-app/MouthOfTruth.Editor.Tests.csproj /m:1
```

`--no-restore`는 위 빌드나 Unity Editor가 NuGet restore를 한 번 끝낸 뒤 반복 검증할 때만 사용합니다.

Unity EditMode 테스트:

```bash
/Applications/Unity/Hub/Editor/6000.4.1f1/Unity.app/Contents/MacOS/Unity \
  -batchmode \
  -nographics \
  -projectPath unity-app \
  -runTests \
  -testPlatform EditMode \
  -testResults /tmp/mouth-of-truth-editmode-results.xml
```

자동 테스트 범위:

- Python 브리지 교환 형식, 판정 정책, 얼굴/음성 점수 규칙
- Unity 상태 머신, 손 머무름 선택, 답변 종료 정책, 결정적 대체 판정
- Unity 런타임/에디터 C# 컴파일

장비가 필요한 Ultraleap 손 입력, 마이크 녹음, 웹캠 캡처, 실제 모델 지연 시간은 릴리스 전 현장 수동 QA로 확인합니다.

금지 패턴 검색:

```bash
git grep -n -I --fixed-strings "$HOME" -- . ':!unity-app/Packages/com.ultraleap.tracking'

PUBLIC_RELEASE_SECRET_PATTERN='(api[_-]?key|access[_-]?token|auth[_-]?token|secret|password|PRIVATE KEY)'
git grep -n -I -E "$PUBLIC_RELEASE_SECRET_PATTERN" -- . ':!docs/setup-and-release.md' ':!unity-app/Packages/com.ultraleap.tracking'
```

Windows PowerShell:

```powershell
git grep -n -I --fixed-strings $env:USERPROFILE -- . ':!unity-app/Packages/com.ultraleap.tracking'
```
