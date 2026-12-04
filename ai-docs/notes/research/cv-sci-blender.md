# What changed: OpenCV, matplotlib, SciPy, scikit-image, Blender bpy

Researched 2026-12-03 from primary sources (PyPI JSON, official release notes, OpenCV wiki). Scope: changes a model trained to mid-2025 would get wrong. Ranked by how likely an agent hits each one.

## Current versions (PyPI, checked 2026-12-03)

| Package | Latest | Released | Python |
|---|---|---|---|
| opencv-python | 5.1.0.95 | 2026-11-17 | wheels up to 3.14 |
| matplotlib | 3.11.2 | 2026-09-11 | >=3.11 |
| scipy | 1.18.1 | 2026-08-21 | see release notes |
| scikit-image | 0.26.0 | 2025-12-20 | >=3.11 |
| bpy (PyPI module) | 5.3.0 | 2026-11-10 | ==3.13 only (4.2.0, 4.5.0 and 5.0.0 were ==3.11) |

Sources: https://pypi.org/project/opencv-python/ , https://pypi.org/pypi/{matplotlib,scipy,scikit-image,bpy}/json

## opencv-python (cv2): 4.x to 5.x

Source for all rows: https://github.com/opencv/opencv/wiki/OpenCV-4-to-5-migration (OpenCV 5.0 released 2026; 5.1.0.95 on PyPI 2026-11-17).

1. **5.0: `cv2.ml` gone from the main package.** Agent writes `cv2.ml.SVM_create()` / `cv2.ml.KNearest_create()`. Correct: install `opencv-contrib-python` (only one cv2 variant per env) or use scikit-learn.
2. **5.0: Haar/HOG detectors moved to contrib.** Agent writes `cv2.CascadeClassifier(cv2.data.haarcascades + ...)` against plain `opencv-python`. Correct: `cv2.FaceDetectorYN.create(...)` (DNN, ONNX model), or contrib package. Pin `opencv-python<5` if legacy code must run.
3. **5.0: Caffe and Darknet DNN importers removed.** Agent writes `cv2.dnn.readNetFromCaffe(...)` / `readNetFromDarknet(...)` (YOLO cfg/weights). Correct: convert to ONNX, `cv2.dnn.readNetFromONNX(path)`; force old engine with `engine=cv2.dnn.ENGINE_CLASSIC` if the new engine fails.
4. **5.0: `VideoCapture.get()` returns -1 (not 0) for unsupported properties.** Agent checks `if cap.get(cv2.CAP_PROP_FPS) == 0`. Correct: `if val < 0` (and keep a `<= 0` guard for FPS).
5. **5.0: SURF, BRIEF, FREAK, LUCID, DAISY moved to contrib** (features2d became `features`; `cv2.SIFT_create`, `cv2.ORB_create` unchanged). Agent writes `cv2.xfeatures2d` calls on base package. Correct: contrib package or SIFT/ORB.
6. **5.0: 1D vectors map to true 1D arrays, not Nx1.** Agent indexes results as `pts[:, 0]` expecting (N,1). Correct: check `.shape` / `ravel()` before indexing.
7. **5.0: `INTER_NEAREST` resize now matches Pillow.** Pixel-exact test baselines from 4.x break; regenerate baselines rather than "fix" code.

## matplotlib 3.9 to 3.11

Sources: https://github.com/matplotlib/matplotlib/tree/v3.11.2/doc/api/prev_api_changes (api_changes_3.9.0/, 3.10.0/, 3.11.0/ removals, behaviour, deprecations).

1. **3.11 (removed; deprecated 3.7/3.9): `matplotlib.cm.get_cmap` removed** (top-level `cm.register_cmap`, `cm.unregister_cmap` already gone in 3.9). Agent writes `cm.get_cmap("viridis")`. Correct: `matplotlib.colormaps["viridis"]` or `matplotlib.colormaps.get_cmap(x)`; `plt.get_cmap` still exists.
2. **3.11: `boxplot(labels=...)` removed.** Correct: `ax.boxplot(data, tick_labels=[...])`.
3. **3.11: `plot_date` removed.** Correct: `ax.plot(dates, y)` with datetime values (plus `fmt` if needed).
4. **3.11 deprecated: `vert=` on `boxplot`/`bxp`/`violinplot`, and `rcParams["boxplot.vertical"]`.** Correct: `orientation="horizontal"` / `"vertical"`.
5. **3.11 pending-deprecated: in-place colormap edits** (`cmap.set_bad/set_under/set_over`). Correct: `cmap = cmap.with_extremes(bad="k", under="w")`.
6. **3.10 deprecated: extra positional args to plotting functions.** Agent passes config positionally. Correct: keyword arguments for everything past the data.
7. **3.9 removed: `matplotlib.tri.*` submodules** (`from matplotlib.tri.triangulation import Triangulation`). Correct: `from matplotlib.tri import Triangulation`.
8. **3.11 deprecated: `clabel` on `contourf` output; 3.11 removed: timer `start(interval)`.** Correct: overlay `ax.contour(...)` then `clabel` that; set `timer.interval` or pass interval to `fig.canvas.new_timer(interval=...)`.

## SciPy 1.14 to 1.18

Sources: https://github.com/scipy/scipy/tree/main/doc/source/release ( `1.14.0-notes.rst` ... `1.18.0-notes.rst` ), index https://docs.scipy.org/doc/scipy/release.html

1. **1.14: `integrate.simps`, `trapz`, `cumtrapz` removed.** Correct: `simpson`, `trapezoid`, `cumulative_trapezoid`; `simpson(..., even=)` also removed.
2. **1.14: `interpolate.interp2d` is an empty stub that raises.** Correct: `RegularGridInterpolator` (gridded) or `RectBivariateSpline`; scattered data: `griddata`/`CloughTocher2DInterpolator`.
3. **1.15: `scipy.misc` emptied** (`misc.face()`, `misc.ascent()`, `misc.derivative`). Correct: `scipy.datasets.face()` (needs `pooch`), `scipy.differentiate.derivative`.
4. **1.17: `special.sph_harm`, `lpmn`, `clpmn`, `lpn` removed.** Agent writes `sph_harm(m, n, theta, phi)`. Correct: `special.sph_harm_y(n, m, theta, phi)` (note argument order and theta/phi meaning swapped), `assoc_legendre_p_all`, `legendre_p_all`.
5. **1.17: `linalg.kron` removed.** Correct: `numpy.kron`.
6. **1.14: `linalg.pinv(cond=, rcond=)`, `eigh(turbo=, eigvals=)`, sparse solvers `tol=` and `gmres(restrt=)` removed.** Correct: `pinv(atol=, rtol=)`, `eigh(subset_by_index=[lo, hi], driver=)`, `cg(..., rtol=)`, `gmres(restart=)`.
7. **1.15: `integrate.quadrature`, `romberg` and `signal` wavelets (`cwt`, `ricker`, `morlet`) removed.** Correct: `quad`/`quad_vec`, PyWavelets for wavelets.
8. **1.17: `scipy.odr` deprecated (to be removed); 1.16: `special.comb/perm(exact=True)` with non-integers raises; 1.18: `stats.rankdata` always returns float.** Plan away from `odr`; cast inputs to int; do not rely on int ranks.

## scikit-image 0.24 to 0.26

Sources: https://github.com/scikit-image/scikit-image/tree/main/doc/source/release_notes (`release_0.25.rst`, `release_0.26.rst`), index https://scikit-image.org/docs/stable/release_notes/index.html

1. **0.25 deprecated: `morphology.square`, `rectangle`, `cube`.** Correct: `morphology.footprint_rectangle((n, n))` / `((n, n, n))`.
2. **0.26 deprecated: `morphology.binary_erosion/dilation/opening/closing`.** Correct: `erosion`, `dilation`, `opening`, `closing` (work on bool images).
3. **0.26 deprecated: `remove_small_objects(min_size=)` and `remove_small_holes(area_threshold=)`.** Correct: `max_size=`; note the threshold semantics changed (it is the largest size removed), so `max_size = old_min_size - 1` for the same result. Check the docstring.
4. **0.26 deprecated: `Model().estimate(data)` and `Transform().estimate(src, dst)`.** Correct: `CircleModel.from_estimate(data)`, `AffineTransform.from_estimate(src, dst)` (class methods); model `.params` deprecated in favor of named attributes (`origin`, `direction`, `center`, `radius`).
5. **0.26: transform constructor args keyword-only (except `matrix`).** Agent writes `AffineTransform(None, 1.5, 0.2)`. Correct: `AffineTransform(scale=1.5, rotation=0.2)`.
6. **0.25 deprecated: `io.imshow`, `io.imshow_collection`, `io.show` and the io plugin system.** Correct: matplotlib `plt.imshow` (or napari); read/write with `skimage.io.imread` or `imageio.v3` without `plugin=`.
7. **0.25 removed: `morphology.skeletonize_3d`, `feature.plot_matches`.** Correct: `skeletonize` (handles 3D), `feature.plot_matched_features`.
8. **0.26 deprecated: `num_threads` (rolling_ball), `num_workers` (cycle_spin); old regionprops keys like `"BoundingBox"`.** Correct: `workers=`; lowercase snake_case property names (`"bbox"`).

## Blender bpy, 4.2 LTS to 5.x

Sources: https://developer.blender.org/docs/release_notes/5.0/python_api/ , https://developer.blender.org/docs/release_notes/4.4/python_api/ , https://developer.blender.org/docs/release_notes/5.1/python_api/ . Blender 5.0 released 2025-11-18; bpy 5.3.0 on PyPI 2026-11-10 needs Python 3.13 exactly (4.2 to 5.0 needed 3.11).

1. **5.0: legacy Action API removed (`action.fcurves`, `action.groups`, `action.id_root`); slotted actions since 4.4.** Agent writes `obj.animation_data.action.fcurves.find("location", index=2)`. Correct: `from bpy_extras import anim_utils; cb = anim_utils.action_ensure_channelbag_for_slot(action, obj.animation_data.action_slot); cb.fcurves.ensure("location", index=2, group_name="G")`. After `ad.action = act`, set `ad.action_slot = act.slots[0]` if not auto-assigned.
2. **5.0: `scene.node_tree` removed; `scene.use_nodes` is a no-op (removal in 6.0).** Agent writes `scene.use_nodes = True; scene.node_tree.nodes["Render Layers"]`. Correct: `tree = bpy.data.node_groups.new("Comp", "CompositorNodeTree"); scene.compositing_node_group = tree; tree.nodes.new("CompositorNodeRLayers")`, output via `NodeGroupOutput` and `tree.interface`.
3. **5.0: EEVEE engine id is `BLENDER_EEVEE` again (4.2 to 4.5 used `BLENDER_EEVEE_NEXT`).** Correct for 5.x: `scene.render.engine = "BLENDER_EEVEE"`; branch on `bpy.app.version` if a script spans both.
4. **5.0: `bpy.props`-defined properties no longer reachable by dict syntax.** Agent writes `scene["cycles"]` or `obj.my_addon["prop"] = 1` to bypass getters. Correct: attribute access (`scene.cycles.samples`), `obj.property_unset("x")`, and `obj.bl_system_properties_get()` for versioning old data. `set=` without `get=` now errors; use `options={"READ_ONLY"}` and new `get_transform`/`set_transform`.
5. **5.0: `bgl` module and `Image.bindcode` removed; GLSL-file shader creation removed.** Correct: `gpu` module, `gpu.texture.from_image(img)`, `gpu.shader.from_builtin(...)` / `gpu.types.GPUShaderCreateInfo`.
6. **5.0: render passes renamed (`"Z"` to `"Depth"`, `"DiffCol"` to `"Diffuse Color"`, `"IndexMA"` to `"Material Index"`); `ImageFormatSettings.media_type` must be set before `file_format`; Boolean solver `"FAST"` renamed `"FLOAT"`.** Correct: `settings.media_type = "IMAGE"` then `settings.file_format = "PNG"`; use new pass names.
7. **4.4/5.0 renames: `bpy.types.Sequence` to `Strip` (4.4); VSE uses `context.sequencer_scene` (5.0); `GreasePencilv3` to `GreasePencil`, `bpy.data.grease_pencils_v3` to `bpy.data.grease_pencils`, old GP annotation types to `Annotation*` (5.0); `brush.sculpt_tool` to `brush.sculpt_brush_type` (5.0).** 5.1 renames strip time properties (old names deprecated until 6.0).
8. **5.0: compositor File Output node: `base_path`, `file_slots`, `layer_slots` removed.** Correct: `node.directory`, `node.file_name`, `node.file_output_items[0].name`. Also: deprecated compositor nodes replaced by shader-node equivalents (`CompositorNodeGamma` to `ShaderNodeGamma`), `mathutils` vectors now float32 via buffer protocol, and helper modules like `rna_info`, `bl_ui_utils` made private.

## Not verified here

- OpenCV 5 Python API beyond the migration wiki (no per-function changelog fetched).
- SciPy 1.18 requires_python value (PyPI JSON field not checked).
- Material `use_nodes` status in Blender 5.x (not in the 5.0 notes read).
