# Enhancement milestone — 2026-09-24

Implemented: CPU Lanczos resize to 1920/3840 longest edge, strength-controlled sharpening, EXIF orientation, alpha preservation, metadata-free PNG outputs, original/result toggle, download, browser sequential bulk selection (up to 20), existing persisted job history. No GPU, model or ComfyUI needed for enhancement.

Verification: `python -m unittest discover -s tests -v`: 11 tests passed in 11.633s. New tests execute real Pillow image processing and HTTP requests: dimensions, strength effects, orientation, alpha, bad inputs, two queued jobs without a checkpoint or ComfyUI, input retrieval, output decoding, restart byte equality. Existing generation tests use fake ComfyUI. Extracted UI script passed `node --check`.

Not verified: visual browser interactions (Playwright browser executable unavailable), physical phone, current laptop performance, photographic quality on user photos. Browser bulk controls are implemented but not end-to-end browser tested. No remotely hosted phone app. AI detail restoration and masked inpainting remain unfinished. Classical resizing cannot recover missing real detail.

Run instructions are in README.md. Existing draft PR #3 includes this milestone; main is unchanged.
