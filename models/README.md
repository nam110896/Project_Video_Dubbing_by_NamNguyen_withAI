# Model files

Large model weights and FFmpeg binaries are provided by the Windows installer.
For source development, install the supported Windows build and run
scripts/prepare_runtime.ps1. It copies bundled resources without copying
projects, voice caches, accounts or credentials.

Keep model_manifest.json and its matching OCR/Piper files. VieNeu Nano uses
the ONNX graphs and configuration in models/nano. Offline translation uses
matching CTranslate2 model directories under models/offline_translation.
Keep the supplied manifests and third-party license/attribution notices.
