---
name: photaix-debug-editor
description: Reproduce and repair PhotoAIX controls that look complete but do not edit images. Use for broken enhancement, disappearing photos, missing tool controls, routing failures or inconsistent previews.
---

# Debug the existing editor

1. Identify the actual generated project's source and current preview. Distinguish it from an older exported baseline. Preserve a restorable snapshot and work on a new branch.
2. Reproduce the reported action with a test image. Record the selected tool, image dimensions, mask coverage, handler invoked, network request/response, console error and downloaded output. Do not log image payloads or secrets.
3. Trace one path: control -> state -> validation -> operation/worker -> decoded result -> preview -> export. Locate the first failed boundary. Label hypotheses until supported by evidence.
4. Preserve the current design and settings. Check both browser and Python tool sets before consolidating. Avoid unrelated visual redesign.
5. Patch the smallest cause that explains the failure. Cover it with a meaningful regression test. Exercise the actual browser path after the fix.
6. Report the confirmed cause, changed file, tested action and remaining blocker. Distinguish user reports, reproduced failures and unverified claims.

For the reported cases:
- Enhancement: compare original/preview/export pixels and dimensions; inspect processing rather than judging a CSS zoom.
- Remove: inspect whether it activates an edit tool, clears state, erases the canvas, inverts a mask, or sends a malformed worker request. Do not assume which occurred.
- Hair color: follow command routing into the selected tool and visible panel; verify a usable brush and picker exist.

Keep local operations working while model inference is unavailable. Expose missing setup plainly. Never mark a tool fixed merely because it compiles, renders or displays a success toast.
