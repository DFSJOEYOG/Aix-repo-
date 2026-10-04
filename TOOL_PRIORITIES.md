# Tool priorities — Joe's build order

This is the product order for the personal-first AI Creator Studio. Build each tool end to end: phone/desktop control → API → actual image workflow → saved original/result → visible result/history. Do not expose a tool as complete based on a button or fake-provider test. Keep tools independently selectable in a site configuration so a smaller app can combine only the needed tools. A paid product can follow after the personal workflow works.

## P0 — Enhance / HD / 4K (build next)

One photo in, enhanced photo out. Offer target sizes **HD (long edge up to 1920 px)** and **4K (long edge up to 3840 px)**, preserving aspect ratio and never claiming new detail when a simple resize is all that ran. A **strength slider, 0–100**, controls the enhancement effect. Show the original and result side by side with zoom, export at actual pixel dimensions, and retain the recipe in history. Define model/provider settings only after checking available GPU and a real workflow. Measure quality on sharp text, skin, hair, low-light noise, and compression artifacts; reject obvious waxy faces or invented lettering. Confirm output dimensions from the file, not the UI label.

The initial slider is interpreted as enhancement **strength/sharpness**; Joe called it “harness.” Confirm the precise behavior during the first visual test.

## P1 — Bulk editor

Reuse P0 as an operation on multiple photos. Upload several images, apply one preset/strength/output size to all (with optional per-photo override), show per-item queued/running/completed/failed states, retry failures without rerunning successes, and download each result or a ZIP. Set limits based on measured GPU memory, time, and storage. Preserve each original and settings. Test mixed portrait/landscape files, one bad input among valid files, cancellation/retry, and an interrupted batch.

## P2 — Masked inpainting workspace

Brush/lasso a region; edit only that region. Start with **remove object**, **replace/recolor an item or hair**, and **refine/regenerate selected area**. Offer mask size/feathering, undo, before/after comparison, and controllable change strength. Treat clothing as an object that can be selected for removal or replacement; exact results depend on the model and masked prompt. Do not claim pixels under clothing can be recovered from the source. Test hair edges, background continuity, hands, and whether unmasked pixels remain stable.

## P3 — Enlarge / decrease / refine

Expose three distinct operations instead of an ambiguous slider: **upscale the whole image**, **resize/reposition a selected object or region**, and **refine a masked detail**. Confirm with Joe whether “enlarge/decrease” means selected features, canvas size, brush size, or all three before naming the final controls. Keep a clear before/after and editable history.

## Later

Video enhancement and editing can reuse the job API but need separate duration limits, frames, storage, and progress. Native app packaging, accounts, subscriptions, and payments come after the private phone workflow works.

## Current implementation status (2026-09-23)

- Text-to-image: fake-server tests plus Claude-reported real ComfyUI CPU test using synthetic noise weights; real model/GPU output pending.
- Image-to-image: fake-server HTTP tests pass; real ComfyUI/model/phone checks pending. Draft PR #3.
- P0–P3 above: specified here, not implemented. Do not display them as working tools.

## Platform distribution fact check

An App Store listing demonstrates that a particular app/version is listed. It does not disclose all generation policies or establish the outcome of review for another app. For a future App Store submission, inspect Apple's current published review guidelines at submission time; the personal/private app does not require an App Store listing.
