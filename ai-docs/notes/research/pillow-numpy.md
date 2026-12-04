# Pillow and NumPy: changes an agent trained to mid-2025 gets wrong

Researched 2026-12-03 from primary sources (Pillow docs/release notes, NumPy release notes and migration guide, PyPI JSON). Local Pillow on Mark's machine: 12.3.0.

## Latest versions

| Library | Latest | Released | Python |
|---|---|---|---|
| Pillow | 13.0.0 | 2026-10-16 | >=3.11; classifiers 3.11-3.15 (3.14 official since 12.0, 3.15 since 13.0) |
| NumPy | 2.5.5 | 2026-11-15 | >=3.12 (2.5.0 dropped 3.11); 3.14 supported since 2.4 |

NumPy minor dates: 2.0.0 2024-06-16, 2.1.0 2024-08-18, 2.2.0 2024-12-08, 2.3.0 2025-06-07, 2.4.0 2025-12-20, 2.5.0 2026-06-21. Pillow 12.0.0 2025-10-15 (per scheduled-removal dates), 13.0.0 2026-10-16.

## Pillow (8 findings, ranked)

| # | Version | Change | Agent writes | Correct | Source |
|---|---|---|---|---|---|
| 1 | 10.0 (2023-07) | Resampling constants removed | `img.resize(s, Image.ANTIALIAS)` | `Image.Resampling.LANCZOS` (or `Image.LANCZOS`) | https://pillow.readthedocs.io/en/stable/deprecations.html |
| 2 | 10.0 | Font/text size methods removed | `font.getsize(t)`, `draw.textsize(t)` | `font.getbbox(t)` / `font.getlength(t)`; `draw.textbbox((0,0), t, font=f)`, `draw.textlength` | same |
| 3 | 12.1 (deprecated) | `Image.getdata()` deprecated (warns) | `list(img.getdata())` | `img.get_flattened_data()` (returns tuple) | same |
| 4 | 12.0 (2025-10-15) | `ImageMath.eval()` removed | `ImageMath.eval("a+b", a=im)` | `ImageMath.lambda_eval(lambda a: a["a"]+a["b"], a=im)` or `ImageMath.unsafe_eval(...)` | https://pillow.readthedocs.io/en/stable/releasenotes/12.0.0.html |
| 5 | 11.3 deprecated, 13.0 removed | `Image.fromarray(arr, mode=...)` cannot change data type | `Image.fromarray(a, mode="RGB")` to coerce dtype | Make the array the right dtype/shape (`a.astype(np.uint8)`) and omit `mode`; mode only for L->P, RGB->YCbCr reinterpretation | https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html |
| 6 | 13.0 (2026-10-16) | Saving mode `I` as PNG no longer clips silently (errors) | `img_I.save("x.png")` | `img.convert("I;16").save("x.png")` | same |
| 7 | 10.0 | PyQt5/PySide2 removed from ImageQt; many constants became IntEnums (`Image.Transpose.FLIP_LEFT_RIGHT`, `Image.Dither`, `Image.Palette`) | `Image.FLIP_LEFT_RIGHT` with old Qt5 | `Image.Transpose.FLIP_LEFT_RIGHT`; PyQt6/PySide6 | deprecations.html |
| 8 | 12.0 / 13.0 | Python floor: 12 drops 3.9, 13 drops 3.10; `ImageCms.FLAGS`/`versions()` removed; `get_child_images()` moved to `ImageFile`; `ExifTags.IFD.Makernote` -> `MakerNote`; `Image._show` removed | `ImageCms.FLAGS[...]`, `ImageCms.versions()` | `ImageCms.Flags.X`, `PIL.features.version_module("littlecms2")` | 12.0.0 and 13.0.0 notes |

Coming: `JpegImageFile.load_djpeg` removed in 14 (2027-10-15); IM format removed in 15.

## NumPy (8 findings, ranked)

| # | Version | Change | Agent writes | Correct | Source |
|---|---|---|---|---|---|
| 1 | 2.0 (2024-06-16) | Aliases removed | `np.float_`, `np.NaN`, `np.Inf`, `np.complex_`, `np.string_`, `np.unicode_` | `np.float64`, `np.nan`, `np.inf`, `np.complex128`, `np.bytes_`, `np.str_` | https://numpy.org/doc/stable/numpy_2_0_migration_guide.html |
| 2 | 2.4 (2025-12-20) | Array (ndim>0) to scalar now `TypeError` | `float(arr)` / `int(a[mask])` on a 1-element 1-D array | `arr.item()` or `float(arr[0])` | https://numpy.org/doc/stable/release/2.4.0-notes.html |
| 3 | 2.0 | `copy=False` raises if a copy is needed | `np.array(x, copy=False)` | `np.asarray(x)`; `__array__(self, dtype=None, copy=None)` signature | migration guide |
| 4 | 2.0 removed / 2.4 expired | Functions removed | `np.trapz`, `np.in1d`, `np.product`, `np.cumproduct`, `np.alltrue`, `np.sometrue`, `arr.ptp()`, `arr.newbyteorder()` | `np.trapezoid`, `np.isin`, `np.prod`, `np.cumprod`, `np.all`, `np.any`, `np.ptp(arr)`, `arr.view(arr.dtype.newbyteorder())` | migration guide; 2.4.0 notes |
| 5 | 2.0 | NEP 50 promotion: scalar dtype preserved | expecting `np.float32(3) + 3.0` -> float64; uint8 + Python int overflow silently promoting | result is float32; Python int out of range for dtype raises `OverflowError`; cast explicitly | migration guide |
| 6 | 2.4 | Keyword/arg removals | `np.reshape(a, newshape=...)`, `np.percentile(a, q, interpolation=...)`, `np.sum(gen)` | `np.reshape(a, shape=...)`, `method=...`, `sum(gen)` or `np.fromiter` | 2.4.0 notes |
| 7 | 2.0 | `np.core` private (`np._core`); `np.lib` trimmed; Windows default int now int64 | `from numpy.core import ...`, `np.core.multiarray` | import from `numpy` top level; `np.lib.stride_tricks` etc. still public | migration guide |
| 8 | 2.5 (2026-06-21) | More removals and behavior changes | `np.row_stack`, `np.recfromcsv`, `numpy.distutils`, 2-D `np.cross`, `np.bincount(floats)`; assuming `linalg.eigvals` returns real | `np.vstack`, `np.genfromtxt`, meson/setuptools, 3-D vectors; `eigvals` always complex (use `eigvalsh` for symmetric); `meshgrid` returns tuple; new deprecations: setting `arr.shape`/`arr.dtype`, `np.fix` (use `np.trunc`), in-place `ndarray.resize` | https://numpy.org/doc/stable/release/2.5.0-notes.html |

Also 2.4: `np.round` always returns a copy; `ndarray.ctypes.get_*()` removed; `DTypeLike` no longer includes None. Auto-fix most 2.0 issues: `ruff check --select NPY201`.
