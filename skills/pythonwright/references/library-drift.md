# Library drift

Changes since mid-2025 that a model is likely to get wrong, in the libraries the owner's repos import most (`scripts/imports.py`, 2026-12-03: PIL 41 repos, numpy 34, playwright 16, torch 9, cv2 7, Blender bpy 6). Each line links the research note that holds its primary source and date. Version facts drift: before relying on one, check the installed version (`py -3.14 -c "import X;print(X.__version__)"`) or the release notes.

## Pillow and numpy ([sources](../../../ai-docs/notes/research/pillow-numpy.md))

- `Image.ANTIALIAS` is gone (Pillow 10): `Image.Resampling.LANCZOS`. `font.getsize` and `draw.textsize` are gone: `getbbox` or `getlength`, `textbbox` or `textlength`.
- numpy 2 removed `np.float_`, `np.NaN`, `np.Inf`, `np.complex_`, `np.string_`, `np.unicode_`: use `np.float64`, `np.nan`, `np.inf`, `np.complex128`, `np.bytes_`, `np.str_`.
- numpy 2.4+: `float(arr)` on a 1-D or larger array raises TypeError: `arr.item()`.

## Playwright and patchright ([sources](../../../ai-docs/notes/research/playwright.md))

- `page.accessibility` is removed (1.57): `locator.aria_snapshot()`.
- `launch(devtools=True)` is removed (1.58): `args=["--auto-open-devtools-for-tabs"]`.
- patchright: import from `patchright.sync_api`, install with `patchright install chrome`; Chromium only; `evaluate` runs isolated unless `isolated_context=False`.

## torch, torchaudio ([sources](../../../ai-docs/notes/research/torch.md))

- `torch.load` defaults to `weights_only=True` (2.6+): load state_dicts, or pass `weights_only=False` only for trusted files.
- torchaudio 2.9 removed its I/O layer (`info`, `StreamReader`, sox effects, backends); `load`/`save` need `torchcodec`. torchcodec 1.0.0 ships win_amd64 wheels (PyPI, 2026-12-03) and needs FFmpeg; `soundfile` is the fallback.
- The default PyPI wheel is CUDA 13 (2.11+); old `cu118`/`cu121` index URLs are wrong. TorchScript is deprecated (2.10): `torch.compile` or `torch.export`.

## OpenCV, matplotlib, Blender ([sources](../../../ai-docs/notes/research/cv-sci-blender.md))

- Blender 5 removed the legacy Action API (`action.fcurves`, `action.groups`): use channelbags via `anim_utils.action_ensure_channelbag_for_slot(action, slot).fcurves`.
- OpenCV 5 moved `CascadeClassifier`/HOG to `opencv-contrib-python` and removed the Caffe and Darknet DNN importers; prefer ONNX models and `FaceDetectorYN` (base package).
- matplotlib 3.11 removed `cm.get_cmap` (`matplotlib.colormaps[name]`), `boxplot(labels=)` (`tick_labels=`) and `plot_date`.

## Package management ([sources](../../../ai-docs/notes/research/tooling-practice.md))

- For general uv use (`uv run`, `uvx`, PEP 723 scripts) Astral's own uv skill is the reference; this skill does not repeat it. Do not rely on an activated venv, do not assume pip exists in a uv-made venv, and name the target interpreter when installing.
