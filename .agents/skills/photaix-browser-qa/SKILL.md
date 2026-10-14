---
name: photaix-browser-qa
description: Verify PhotoAIX with actual browser actions and downloaded files. Use before calling enhancement, brush tools, exports, persistence or model integration working, especially when a polished preview hides broken behavior.
---

# Test the user flow, then report evidence

1. Use the actual generated app and build under test. Record its commit/build identifier and environment. A baseline test result does not establish a different preview's correctness.
2. Use public or synthetic test fixtures, including a portrait, a background with a removable object, a rotated JPEG and a transparent PNG. Preserve original bytes.
3. Exercise real browser controls: upload, tool selection, slider, brush drag, erase, undo, apply, compare, save and download. Do not replace this with direct calls to implementation functions.
4. Test Remove with an empty mask and verify the whole photo remains. Draw on one object, apply, compare all unmasked pixels and undo.
5. Type "make hair red"; verify visible active brush/picker and actual selected-area tint. Test brush alignment after zoom and resizing.
6. Enhance and upscale through their actual paths; decode downloaded files and inspect dimensions, pixel changes and quality. Distinguish ordinary resize from an actual model run.
7. Test JPEG/WebP signatures, alpha behavior and filenames. Verify a mixed-validity batch preserves successes.
8. Reload/restart to test saved projects. Simulate a failed/offline worker and confirm local tools and original images remain usable.
9. Test desktop and narrow touch viewports with pointer input, focus, keyboard and scroll behavior. Viewport emulation is not evidence of testing a physical phone.
10. Capture concise screenshots, decoded outputs and relevant logs. Redact secrets. Do not store private user photos in test artifacts.

Report each feature as working/tested, implemented/unverified, setup-blocked or unimplemented. Name the actual test and remaining gap. Mock-provider tests verify protocol only. If no real browser/model is available, state that limit and do not promote the feature on the basis of a rendered UI.
