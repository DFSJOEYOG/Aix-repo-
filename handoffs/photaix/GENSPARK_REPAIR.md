Repair and complete my PhotoAIX web app. I like the current preview's design, settings and options. Keep that visual structure and make the controls work. My budget for the app's dependencies and runtime services is $0: no required paid API, subscription, rented GPU or paid database. Keep the design simple.

START WITH THE SOURCE
I am attaching PhotoAIX_Arena_Source.zip, containing our earlier codebase and full feature brief. Inspect its source/web/, source/studio/, tests, SOURCE_STATUS.md and PHOTAIX_ARENA_BUILD.md. The ZIP is a baseline; it may differ from the generated preview I am reporting. Inspect the current preview's actual code before diagnosing or replacing it. If that export is missing, request it once and continue useful work on the baseline. Preserve the current settings and options; don't replace them with a new landing page.

PROJECT SKILLS TO USE
The same baseline plus the six project skills is in my private repository:
https://github.com/DFSJOEYOG/Aix-repo-/tree/codex/photaix-repair-20261014
Read handoffs/photaix/SKILLS.md and these procedures under .agents/skills/:
- photaix-debug-editor: reproduce the failure and trace the real action/result path.
- photaix-brush-masks: keep brush masks aligned and preserve unselected pixels.
- photaix-enhance-export: process full-resolution pixels and verify exported files.
- photaix-model-worker: install/connect free models and prove actual inference.
- photaix-project-history: preserve originals, versions, saved jobs and character assets.
- photaix-browser-qa: test actual clicks, painting, errors, refresh and downloads.
These are portable SKILL.md instructions, not model weights or a claim that Genspark automatically installs skills. Read the files explicitly when available. If this private repository is not connected, apply the equivalent requirements below and continue with the attached source. Use the debugging skill first, the relevant implementation skill next, and browser QA last.

CURRENT PREVIEW'S OWN STATUS REPORT — ADDRESS THESE ITEMS EXPLICITLY
The preview reports the following. Treat this as its reported status, not proof that the code works:
- Real-ESRGAN: adapter, tiled workflow template and node checks written; no weights and no real inference.
- Tile size is passed to the worker; automatic memory-error shrink-and-retry is not implemented.
- Export is PNG only; JPEG/WebP encoding is still planned.
- Face restoration has a workflow template, is off by default, and has not run.
- LaMa: image plus same-size white-on-black PNG mask contract and workflow construction exist; no weights or real inference.
- Background cutout/replacement has no verified segmentation adapter.
- Natural-language hair/outfit/expression/pose edits are recognised as intents, but have not run.

A recognised intent is routing, not an implemented image-editing engine. Separate UI/routing, adapter, model installation, real inference and visual acceptance in the final status report.

FINISH THE MODEL SETUP PATH
Inspect the current Settings page and the actual source behind this preview:
https://www.genspark.ai/api/code_sandbox_light_git/preview/9bae591e-d1c0-435e-b140-575299ca0b1d/settings.html

This URL was not independently accessible during handoff preparation; inspect it inside your own project environment.
- Identify the worker architecture and hardware actually available. Reuse the current adapters if correct.
- Supply exact free packages, model IDs, verified download sources, file locations, disk requirements and compatible workflow/node versions.
- Add a usable Install models / Connect worker setup path, with the download size and destination visible before the user starts installation. No paid inference.
- Check worker health, authentication, installed nodes, model filenames and available capabilities before enabling an AI tool.
- Run one real upscale and one real image-plus-mask removal end to end when the available runtime supports them; return source/output files and logs. Never use a dummy returned image as proof.
- If this hosted environment cannot run the worker, explicitly separate the working browser app from the local worker. Provide the complete worker code and a Windows 11 setup/start script or reproducible free-session notebook, with one exact remaining user action. Do not assume my localhost is reachable from the hosted preview.
- Do not keep adding buttons while leaving the worker contract incomplete.
- Keep the manual brush and CPU enhancement available regardless of worker readiness.

IMPLEMENT THE REPORTED GAPS
- Tile memory retry: detect a genuine out-of-memory failure, reduce tile size with bounded retries, preserve the same input/seed/settings, clean resources and report the final error. Do not retry unrelated errors or duplicate completed jobs.
- JPEG and WebP are encoder features; implement them without requiring a model worker. Verify that exported bytes/MIME/extension match. JPEG needs an explicit background when exporting a transparent image; preserve alpha in formats that support it.
- Face restoration: retain off-by-default behavior, show before/after, and preserve an unmodified alternative because restoration can change identity.
- Background cutout: implement a real local segmentation adapter or report the exact missing implementation; a checkerboard display is not an alpha channel.
- General prompt edits: validate each supported intent against a real workflow. Do not classify an intent handler as a completed expression/hair/pose tool.
- Do not bundle huge weights in the source ZIP. Provide a reproducible setup/download manifest instead.

EXPORT THE ACTUAL CURRENT PROJECT
Before changing it, save a restorable snapshot. Also give me a downloadable ZIP of the complete source that generated this preview: frontend, backend, adapters, workflows, dependency locks, environment example, tests and start instructions. Exclude secrets, private photos, outputs and model binaries.
The attached earlier PhotoAIX code is a baseline; it is not a substitute for exporting your current generated project.
After repairs, return the updated source ZIP and the confirmed cause/fix for each failure.


FIX THESE THREE FAILURES FIRST

1. ENHANCEMENT
Enhance is not producing the useful improvement I expect. Reproduce it and compare the original, displayed preview and downloaded file. Determine whether the result is unchanged, degraded, incorrectly scaled, or only visually enlarged.
- Process actual full-resolution pixels, not just CSS or a low-resolution thumbnail.
- Make strength change the result; keep a conservative default and preserve color, transparency and aspect ratio.
- Label ordinary resize/sharpen separately from real model-based upscaling.
- A 2x/4x or HD/4K choice must produce the stated file dimensions. Keep the original available.
- Do not show success unless the result has decoded successfully and is downloadable.

2. REMOVE CURRENTLY REMOVES THE WHOLE PHOTO
Clicking Remove must activate an OBJECT-REMOVAL BRUSH. It must never delete the uploaded asset or clear the entire image.
- Keep Delete photo separate from Remove object, with separate actions and handlers.
- Show a brush cursor and selection overlay. Require a painted mask before Apply; an empty mask must not submit an edit.
- Check mask polarity, mask dimensions, image transforms, compositing and event handlers. These are investigation targets, not confirmed diagnoses.
- Define white as edit and black as preserve at the app boundary, then convert correctly for the selected backend.
- Reconstruct only the selected area; preserve pixels outside the mask and its intended feathering. Removal must not simply make the selection transparent.
- Do not use a canvas erase/compositing operation that destroys the source photo.
- On an invalid result, timeout or error, keep the last valid image and show a useful error.
- Keep small-spot repair and clone tools available. Add stronger free local inpainting where the model can actually run.

3. HAIR COLOR SAYS "BRUSH THE HAIR," BUT THERE IS NO BRUSH
When I type "change hair color" or select Color, activate an actual drawing tool and reveal its controls.
- Visible brush, brush size, softness, erase selection, undo stroke, clear selection, color picker and intensity.
- Pointer-down/move/up must paint a visible overlay; mouse and touch must work.
- Align the mask with the photo at different zoom levels, display sizes, device pixel ratios and EXIF orientations. Prevent page scrolling while drawing on touch.
- If no color was supplied, ask for a color while keeping the brush usable. "Make hair red" should preselect red and activate the brush.
- Apply the tint only to the selected hair/area, retaining texture and shading.
- Start with a working manual brush. Add automatic hair selection only when its model works.
- Never ask me to use a control that is hidden, disabled without explanation, or nonexistent.

STATE, SAVING AND JOBS
Keep the original image, working version, preview and mask as separate state. Preserve the original; apply changes transactionally and commit only after validation. Prevent double-submission and stale jobs from replacing a newer edit. Clear or reproject masks when image geometry changes.
Implement before/after, undo/redo, reset, version history, save and downloads. Download the processed image, not the original or preview thumbnail.
Persist originals, results, settings and masks across refresh. Use local SQLite/files for the Python app or IndexedDB blobs for browser-local storage, with backup/export and quota handling. Show the difference between saved and unsaved work.
Use real queued/running/completed/failed states. No simulated processing or success toasts masking a failed request.

INCLUDE AS MUCH OF THIS SCOPE AS POSSIBLE
- Single and bulk enhancement, initially up to 20 photos; per-file progress, cancellation, failure recovery and ZIP downloads.
- Actual 2x/4x AI upscaling, denoising and adjustable sharpening; evaluate free local models such as Real-ESRGAN.
- Brush object removal/inpainting, spot repair and clone; evaluate free local options such as LaMa.
- Hair/area recoloring, brightness, contrast, saturation, crop, rotate, flip and resize.
- Controlled local enlarge/reduce/reshape with undo.
- Background cutout to transparent PNG and background replacement.
- Model-backed prompt edits, expressions/smiles, ordinary outfit replacement and consistent original-character reference workflows.
- A separate organizer for at least six character profiles, reference images, prompts, ideas, looks, finished photos/videos and approved/rejected results.
- Contact sheets, reusable presets and export bundles for my social team.
- Later: uploaded-video trim/crop/export, video enhancement and hardware-feasible local image-to-video generation.
Keep advanced tools in secondary panels so the main editor stays uncluttered. Respect the scope boundaries documented in the attached build brief.

IMPLEMENTATION RULES
Reuse working code and preserve the current interface where possible. The source/web/ browser editor and source/studio/ Python app currently have different tool sets; inspect both and consolidate without losing features.
Use free local software and model weights. A hosted preview is not a GPU, and free cloud GPU availability is not guaranteed. Keep ordinary tools usable without a model. Clearly label model tools "Needs setup" until connected, with the exact missing requirement.
Keep worker tokens server-side. The existing Python server is loopback-only and must not simply be exposed publicly. Preserve the existing ComfyUI contract; masks, multiple references and video require validated extensions.
Use a new genspark/photaix-repair branch if GitHub is connected. Preserve other agents' worker files. Do not overwrite main, purchase services or automatically publish content.

TEST THE ACTUAL USER FLOW
Use real test images, real browser clicks and real downloads:
1. Upload -> enhance -> compare -> download -> verify dimensions and output.
2. Select Remove with no mask -> photo stays intact and Apply is blocked.
3. Brush one object -> remove -> verify unselected pixels and original are preserved -> undo restores the previous version.
4. Type "make hair red" -> visible brush and red picker -> paint -> apply -> only the selected area changes.
5. Repeat brush tests after zooming and on a phone-sized touch viewport.
6. Test transparent PNG, rotated JPEG, invalid upload, unavailable worker, failed job and repeated clicks.
7. Process a mixed valid/invalid batch; successful outputs remain available.
8. Refresh/restart and recover saved work.
9. When claiming an AI tool works, run its real model and provide actual input/output evidence. Mock tests prove integration behavior only.

Do not stop after making the preview look good. Fix the three reported failures first, then continue through every independent feature you can implement. If a model is blocked, finish the other tools and give me one exact setup action.
Return the changed source, a working preview, actual before/after files, browser screenshots, test results and a concise feature table: Working and tested / Needs model or setup / Not implemented. Tell me the confirmed cause and fix for each reported bug. Do not claim success based only on compilation or screenshots of controls.

