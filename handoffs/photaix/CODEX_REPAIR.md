Build and repair PhotoAIX as a working photo-editing web app. Implement the changes, run it and test the actual user flows. Keep my current simple design, settings and options. My budget for required services is $0: no paid APIs, subscriptions, rented GPUs or paid database. I want an app with a useful editor, not just a landing page.

SOURCE AND WORK BRANCH
Repository: https://github.com/DFSJOEYOG/Aix-repo-
Start from: codex/photaix-repair-20261014
Create a new work branch such as codex/photaix-working-editor. Read existing AGENTS.md instructions and handoffs/photaix/AGENTS.md. Preserve other agents' changes, especially worker code; do not reset their work, merge main or replace a published site without an explicit request.

This branch includes our earlier PhotoAIX baseline plus the repair handoff and six skills. PhotoAIX_Arena_Source.zip is an export of the earlier baseline, not the source of Genspark's current preview. If I provide the current Genspark export, inspect and compare it first and preserve the interface I liked. If it is missing, make useful progress in this repository and clearly identify which build you changed. Never claim to have reproduced a bug in an unavailable build.

Read README, dependency files, tests, web/, studio/ and relevant workflow docs before choosing architecture. The browser editor and Python app have different tool sets; preserve working features while integrating them. The baseline's Python server is intended for loopback use, not an unauthenticated public deployment. Use a small maintainable stack and the existing structure where practical.

USE THESE PROJECT SKILLS
Read handoffs/photaix/SKILLS.md. Load the relevant SKILL.md explicitly if automatic discovery is unavailable:
- .agents/skills/photaix-debug-editor/SKILL.md: reproduce, trace and fix the actual failure.
- .agents/skills/photaix-brush-masks/SKILL.md: image-aligned masks, removal and recoloring.
- .agents/skills/photaix-enhance-export/SKILL.md: useful pixel processing and correct downloads.
- .agents/skills/photaix-model-worker/SKILL.md: real free model setup and inference evidence.
- .agents/skills/photaix-project-history/SKILL.md: originals, versions, jobs and persistent assets.
- .agents/skills/photaix-browser-qa/SKILL.md: real clicks, drawing, failure handling and exports.
These are project instructions, not installed model engines. Start with debugging, apply the relevant implementation skill, then verify through browser QA.

FIX THESE THREE FAILURES FIRST
1. Enhance does not deliver the useful improvement I expect. Compare source pixels, preview and download. Determine whether the output is unchanged, worse, stretched, low resolution or incorrectly exported. Process full-resolution pixels with conservative defaults and adjustable strength; preserve aspect ratio, color and alpha. Distinguish ordinary sharpening/resizing from genuine AI upscaling. A 2x/4x selection must produce the stated output dimensions. Keep before/after and the original.

2. Clicking Remove deleted the whole photo. Remove object must activate a visible brush, not delete an asset or clear the canvas. Keep Delete photo, Clear selection and Remove object as distinct actions. Reject an empty mask before starting a job. Trace handlers, mask polarity, coordinates and compositing rather than guessing the cause. Use a same-size mask with white meaning edit and black meaning preserve at the app boundary; adapt it explicitly for each backend. Reconstruct the selected region and composite it onto the last valid image. Preserve pixels outside the intended mask/feather region. A timeout or invalid result must leave the photo intact. Provide undo, spot repair and clone; never relabel erasing pixels as object removal.

3. Hair color tells me to brush the hair, but there is no brush. Typing "make hair red" or choosing Color must activate the brush, reveal a cursor and overlay, and preselect red. Provide size, softness, erase-selection, undo-stroke, clear, color and intensity controls. If color is unspecified, ask for a color while leaving the brush usable. Support mouse/touch, pointer capture/cancel, pan/zoom, display scaling, native pixels, EXIF orientation and device pixel ratio. Prevent scrolling while painting. Apply recoloring only in the selected region and retain texture/shading. Implement manual selection now; automatic hair segmentation requires a separate real model.

CURRENT PREVIEW'S REPORTED GAPS
The Genspark preview reported adapters/templates only for Real-ESRGAN upscaling, LaMa inpainting and optional face restoration; no weights shipped and no real inference was run. It also reported no memory-error tile retry, PNG-only exports, no verified background-segmentation adapter, and prompt intents for hair/outfit/expression/pose without working models. Treat those as reported facts about that preview, not proof about this checkout. Audit this source and close each applicable gap.

MAKE THE ORDINARY EDITOR WORK INDEPENDENTLY
- Upload, preview, crop, rotate, flip, resize, brightness, contrast, saturation, denoise/sharpen, manual recoloring, spot repair, clone and controlled local reshape with undo.
- Separate immutable originals, working versions, masks, overlays and display previews. Validate results before committing edits atomically. Prevent duplicate submissions and stale jobs from overwriting a newer edit. Reproject or clear masks after geometry changes.
- Before/after, undo/redo, reset, save, persistent versions and download the actual processed file.
- PNG, JPEG and WebP encoding without any model worker. Match bytes, MIME and extension. Preserve alpha for PNG/WebP; flatten onto a chosen background for JPEG. Check whether the target runtime actually supports the requested encoder.
- Single and bulk enhancement, initially up to 20 images, with per-file status, cancellation, mixed-success recovery and ZIP download. Do not lose successful files if one fails.
- Persist images, settings and versions across refresh/restart using SQLite/files for the Python app or IndexedDB blobs for browser-local storage. Handle quota/write errors and provide backup/export. Do not put large image data URLs in localStorage.
- Keep the main canvas uncluttered. Put advanced controls in secondary panels. Do not add dead buttons or hide missing functionality behind a success message.

CONNECT REAL FREE MODELS WHERE THE RUNTIME SUPPORTS THEM
Inspect available CPU/GPU, memory, dependencies and model files before selecting a worker. Reuse correct adapters. Consult current primary documentation for exact model files, versions, licenses, workflow nodes and API contracts; do not invent node names or downloads.

Provide a reproducible install/start path with dependency locks, an environment example, model manifest, verified URLs, download sizes, destination paths and any license acceptance needed. Do not commit weights, private photos or credentials. Keep installation downloads explicit. Prefer an isolated local environment. No paid inference calls.

Implement health/capability checks that distinguish a reachable worker, installed nodes, present weights and a model that has actually completed a job. Keep ordinary tools usable when the worker is absent. Return one exact setup action for a missing requirement.

Target Real-ESRGAN or a justified free alternative for genuine 2x/4x upscaling; LaMa or a justified free alternative for brush inpainting; and a verified segmentation model for background cutout/replacement. Optional face restoration stays off by default, with the unmodified alternative preserved because identity can change. Run an actual input through each model before calling the feature tested.

Implement bounded tile-size reduction and retry only for a genuine out-of-memory error. Preserve input/settings/seed, clean resources, avoid duplicate completed jobs and report failure honestly. Check tile seams and output dimensions. Do not retry malformed requests, missing weights or authentication failures as memory errors.

Keep worker tokens server-side and validate upload/output size and format. Do not assume a hosted preview can connect to my Windows 11 localhost. If the current host cannot run inference, finish the local worker code and provide a tested setup/start script where possible, with the exact untested hardware/model step stated. Free cloud GPU availability is not guaranteed; do not claim unlimited free hosting. Do not expose the existing private server through an unauthenticated public tunnel.

CONTINUE THROUGH THE GENERAL FEATURE SCOPE
After the three failures and reliable saving/export, implement as much as the available runtime supports: background transparency/replacement; natural-language general edits; ordinary outfit replacement; expressions/smiles; pose changes; consistent original-character references; presets and contact sheets.

Add a separate organizer for at least six character profiles, reference images, prompts, looks, ideas, finished photos/videos and approved/rejected results. Keep each character's assets isolated and exportable for my social team. Saving an asset must not automatically publish or message anyone.

Later priorities are uploaded-video trim/crop/export, video enhancement and hardware-feasible local image-to-video. Respect the scope boundaries in the original build brief. Build the functional core before adding speculative advanced controls. A recognised prompt intent is routing, not a working editing engine.

VERIFY THE ACTUAL USER EXPERIENCE
Inspect and run the existing tests; add only meaningful regressions for concrete failures. Baseline mock/protocol tests are not proof that this build or an AI model works. Run the app in a real browser where available and use non-private fixtures:
1. Upload -> enhance at two strengths -> compare -> download -> decode and verify dimensions/result.
2. Remove with no mask -> Apply blocked and photo unchanged.
3. Paint a small mask -> remove -> verify unselected pixels and original -> undo.
4. "Make hair red" -> brush/cursor/color visible -> draw -> apply -> only selection changes.
5. Repeat after zoom/pan and with touch input; distinguish emulation from a physical-phone test.
6. Export transparent PNG, JPEG with chosen background and WebP -> verify signatures, decoding and alpha behavior.
7. Invalid upload, unavailable worker, failed/empty result, repeated clicks and stale jobs -> keep last valid image and useful error.
8. Mixed valid/invalid batch -> retain successes; refresh/restart -> restore saved work; export and restore a backup.
9. For each claimed model capability, capture an actual input/output pair, model/version/settings and successful job evidence. Mock results only validate the interface contract.

FINISH AND HAND BACK
Continue autonomously through independent work. If a specific model/hardware resource is unavailable, finish everything else and state the exact blocked step. Do not ask routine implementation questions that the source and these requirements already answer.

Deliver the complete changed source, reproducible start instructions, a working preview if available, actual before/after files, relevant browser screenshots and the checks you ran. For each of the three reported failures, separate reproduced behavior, confirmed cause and fix from any hypothesis about unavailable source. Include a compact status table: Working and tested / Implemented but not run / Needs setup or model / Not implemented. State any remaining user action precisely. Do not claim completion from successful compilation, visible buttons or a workflow template alone.
