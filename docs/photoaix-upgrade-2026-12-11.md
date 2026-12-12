# PhotoAIX upgrade — Joey's requirements, 2026-12-11
Status: implementation handoff, not completed fixes. README identifies this repo as local ComfyUI studio; locate Grok's current editor and dashboard integration before changing code.

## P0 editor fixes
Sticker: create independent alpha layer with move, scale, rotate, flip, anchor and touch handles. Reshape: non-destructive displacement brush push/pull/enlarge/shrink/restore, size and strength; map pointer through inverse viewport transform. Undo/redo: command log plus periodic snapshots, IndexedDB persistence, history starts blank, no silent 3-edit cap; branch history after undo. Mobile: Pointer Events, pinch anchored at midpoint, pan, pointer capture, high zoom, no export resolution changes. Test iOS Safari and desktop.

## P0 isolated AI edits
Keep immutable source. User selects mask via brush/lasso/rectangle/subject. Crop bounding box, replace every pixel outside mask with neutral fill before sending to worker, never send original full image in strict mode. Map output back to original coordinates, composite only inside mask; feather inward. Assert exact pixel equality outside mask on lossless output. Preview and cancel; undo as one operation. Strict crop may limit context and additions beyond selection; offer explicitly expanded selection. Video: track mask, generate crop sequence, composite onto original frames; static background for image-to-video. Test pixel lock before lossy encoding, temporal consistency and tracking failures.

## Photo features
Hair color/style, remove/add glasses, tattoos, chains/jewelry, custom prompt. Add a Friend: two references, independent layers, match scale/perspective/light/shadows; preview. Combine: independent A/B editors, third composite editor with drag/drop, layer transforms, blending, masks and independent history. Preserve original dimensions and alpha. Keep existing red/black design.

## Video
Separate workspace: trim/split, subject cutout/tracking, 4K upscale, extension, auto brighten/enhance, smart cuts using blur/exposure/scene detection with editable suggestions, highlight remix, selected-region image-to-video, MP4 export. Use FFmpeg for deterministic operations. Distinguish actual super-resolution from resize. Queue jobs, progress/cancel, chunking, disk cache.

## Model candidates (not installed or tested)
- https://huggingface.co/Qwen/Qwen-Image-Edit-2511 — Apache-2.0, 20B, multi-image editing and identity consistency; candidate for hair/accessories/add friend.
- https://huggingface.co/SceneWorks/Mage-Flow-Edit — 4B editing candidate; verify license, exact checkpoint and compatibility.
- https://huggingface.co/PANDATREE/BRIDGE — isolated local edit research adapter; Qwen variant Apache-2.0, FLUX variants noncommercial; requires custom backend.
- https://huggingface.co/Wan-AI/Wan2.1-I2V-14B-480P-Diffusers — image-to-video candidate, GPU required; verify license and current alternatives.
User's specific model URLs pending. Do not claim these are uncensored or latest across all releases. Model registry should record upstream ID, pinned revision, license, task, format, required RAM/VRAM, dependencies, checksum and test status. Store links/config in Git, weights in ignored local cache. Verify safetensors, avoid unreviewed remote code, never commit tokens. Free weights do not guarantee free inference. Existing low-RAM CPU laptop cannot reasonably run large diffusion models; keep deterministic tools local and optional authorized GPU worker. No paid services without approval.

## Acceptance
Actual sticker transforms, reshape brush, 50+ undo operations back to blank, mobile pinch/pan, two-source composite, exact outside-mask pixel preservation, real model output, video temporal tests, export dimensions, no fake buttons. Report commits, live URL, tests and blockers. Preserve working code; coordinate with Grok and Claude.