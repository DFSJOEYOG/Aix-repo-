# Photo editor milestone — 2026-09-24

Implemented in the existing local app:

- New responsive front page with a top command helper, photo upload and tool sidebar.
- Commands choose settings; they are a deterministic parser, not an LLM. Examples: `enhance 4k`, `hair red`, `brighten`, `black and white`, `crop square`, `resize 1200`.
- HD/4K CPU resize and sharpening; up to 20 uploaded photos can be enhanced sequentially. Stop-after-current control and per-photo failure reporting.
- Manual color brush with selectable color/intensity, stroke undo and clear. Can tint hair or other selected regions while retaining shading. No automatic segmentation.
- Brightness, contrast and saturation adjustments.
- Centered crop presets: square, 4:3, 3:4, 16:9 and 9:16.
- Whole-image enlargement/reduction to 64–3840 pixels on the longest edge, preserving proportions. This is not a local reshape brush.
- Before/result comparison, PNG download, persisted history and a use-result-for-next-edit flow.
- Existing generation preview remains at `/generation`.

## Verification

`python -m unittest discover -s tests -v`: 15 tests passed (10.794 seconds). Tests execute real image processing and the HTTP API without a GPU. Color tests verify every unselected pixel is preserved and alpha remains identical. Other checks cover crop/resize sizes, grayscale/brightness changes, malformed settings, enhancement, saved input/output and restart persistence. Generation adapter tests still use fake ComfyUI.

Five Node command-parser assertions passed. JavaScript syntax and Python compilation passed.

Browser rendering and real pointer/touch interactions are not verified: Chromium was unavailable and its download failed. Physical phone access is not deployed. Photographic quality needs evaluation with user photos. Existing historical milestone documents describe their own earlier verification, not the current UI.

## Not implemented

Automatic hair selection, model-powered restoration, object removal, local reshape, AI conversation and remote phone deployment. No cloud/model call is made by the new adjustment tools.

## Run

Use branch `codex/img2img-preview`, then from the repository directory:

```powershell
py -m pip install -r requirements.txt
py -m studio
```

Open http://127.0.0.1:8765 on that computer. For an editor-only configuration, set `STUDIO_SITE_CONFIG=site.photo.json` before starting. It enables enhancement and adjustments only.

Photos are bounded to PNG/JPEG, 10 MB, 4096 pixels per edge and 16 megapixels. Edits process on the host computer. Completed images are saved to its data directory. Keep the page open for bulk processing. Use result for next edit clears the previous selection and makes the output the new source.
