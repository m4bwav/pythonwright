# torch, torchaudio, torchvision, safetensors: what changed (checked 2026-12-03)

Sources: GitHub release pages, fetched 2026-12-03. Caveat: the fetch summarizer printed years shifted (e.g. "2024" for 2026 releases); all dates below were re-checked against PyPI upload_time (https://pypi.org/pypi/<pkg>/<version>/json) and match (verified 2026-12-03).

## Latest versions
| Library | Latest | Date |
|---|---|---|
| torch | 2.15.0 | 2026-10-28 |
| torchaudio | 2.11.1 (no 2.12+ listed; maintenance mode) | 2026-10-28 |
| torchvision | 0.29.2 | 2026-10-28 |
| safetensors | 0.9.0-rc.1 (stable 0.8.0, 2026-06-09) | 2026-09-24 (verified 2026-12-03) |

## torch (https://github.com/pytorch/pytorch/releases)
1. **2.6+ (Jan 2025) / 2.15 (2026-10)**: `torch.load` defaults to `weights_only=True`; 2.15 also drops nested tensors from the default allowlist. Wrong: `torch.load(path)` on a pickled full model or arbitrary objects. Right: load state_dicts; for trusted files `torch.load(path, weights_only=False)` or `torch.serialization.add_safe_globals([...])`.
2. **2.9 (2025-10)**: Python 3.9 dropped, minimum 3.10. 2.13 dropped 3.13t free-threaded wheels (use 3.14t); 2.15 adds 3.15 wheels. Wrong: pinning a new torch on 3.9. Right: Python 3.10-3.14 (3.14 supported).
3. **2.11 (2026-03)**: PyPI default wheel is CUDA 13.0; CUDA 12.8 dropped from binaries in 2.12; Volta (V100, SM 7.0) dropped from CUDA 12.8+ builds in 2.11. Wrong: `--index-url .../whl/cu121` / cu118 with a current torch. Right: default PyPI wheel (cu130) or the current index (e.g. cu130) from pytorch.org get-started.
4. **2.10 (2026-01)**: TorchScript deprecated, not guaranteed on Python 3.14. Wrong: `torch.jit.script/trace` for new deployment code. Right: `torch.compile` or `torch.export`.
5. **2.9 (2025-10)**: `torch.onnx.export` defaults to `dynamo=True`, opset 20. Wrong: assuming TorchScript exporter behaviour/opset 18. Right: pass `dynamo=False` explicitly only if the legacy path is needed; expect opset 20.
6. **2.14 (2026-09)**: `torch.cholesky`, `torch.qr` (and Tensor methods) removed. Right: `torch.linalg.cholesky`, `torch.linalg.qr`.
7. **2.14 (2026-09)**: `use_cuda=` removed from `torch.profiler.profile` / `torch.autograd.profiler.profile`. Right: `activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]`.
8. **2.13 (2026-07)**: named tensors removed (`Tensor.names`, `rename`, `align_to`, `names=` args). 2.11: `torch.hub.load` default `trust_repo="check"` prompts; pass `trust_repo=True` in scripts.

## torchaudio (https://github.com/pytorch/audio/releases)
1. **2.9 (2025-10)**: most APIs flagged "drop" in 2.8 are removed (I/O backends, `torchaudio.info`, StreamReader/StreamWriter, sox effects, prototype, many models/datasets helpers). Wrong: `torchaudio.io.StreamReader`, `torchaudio.info`, `torchaudio.sox_effects`, `set_audio_backend`. Right: TorchCodec (`torchcodec.decoders.AudioDecoder`, `torchcodec.encoders.AudioEncoder`).
2. **2.9**: `torchaudio.load`/`save` now run on TorchCodec; `torchcodec` must be installed (and FFmpeg). Wrong: `torchaudio.load(path, backend="soundfile")` expecting no extra deps. Right: `pip install torchcodec`, or use TorchCodec directly.
3. **2.8 (2025-08)**: `load_with_torchcodec()` / `save_with_torchcodec()` added as drop-in bridges. Note 2.8 notes said TorchCodec lacked Windows support then; torchcodec 1.0.0 on PyPI now ships win_amd64 wheels (verified 2026-12-03); FFmpeg still required, soundfile is the fallback.
4. **2.10/2.11 (2026)**: no new features; kept only C++/CUDA ops `lfilter`, `RNNTLoss`, `CUCTC`, `forced_align`, `overdrive` plus transforms/functional. Treat torchaudio as maintenance-only; versions track torch (2.11.1 needs torch 2.11+, mismatched CUDA major raises).

## torchvision (https://github.com/pytorch/vision/releases)
1. **0.26 (2026-03)**: video decode/encode removed (`torchvision.io.read_video`, `VideoReader`, `write_video`). Right: TorchCodec `VideoDecoder` / `VideoEncoder`.
2. **0.29 (2026-09)**: `torchvision.io` image decoders/encoders (`decode_image`, `read_image`, `encode_jpeg`...) deprecated, TorchCodec recommended. Still work; expect warnings.
3. **0.25 (2026-01)**: v2 KeyPoints no longer clamped after transforms; add `SanitizeKeyPoints` explicitly.
4. Long-standing (0.15+, removal done in later releases): `pretrained=True` replaced by `weights=ResNet50_Weights.DEFAULT`; prefer `torchvision.transforms.v2`. Version pairing: 0.29.x needs torch >= 2.14.

## safetensors (https://github.com/huggingface/safetensors/releases)
1. **0.8.0 (2026-06-09)**: minimum Python 3.10.
2. **0.8.0**: Rust `serialize`/`serialize_file` take `TensorSpec` instead of dicts; `TensorIndexer::Narrow` gains `step` (Rust API only; Python `save_file`/`load_file`/`safe_open` unchanged).
3. **0.6.0 (2025-06; 0.6.0rc0 on PyPI 2025-06-16, no final 0.6.0 wheel, verified 2026-12-03)**: `Dtype.size()` deprecated for `bitsize()` (Rust).
4. **0.8.0 / 0.9.0-rc.1**: additive (MPS direct load, `backend=` for pread, 3.14t wheels); Python 3.14 supported.
