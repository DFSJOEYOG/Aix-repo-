# Hosted photo editor

The `web/` directory contains the browser editor published as a private Site. All edits run in the browser: photos are opened locally and are not uploaded to our server. Closing the tab clears in-memory history; download anything you need first. The private URL is given to the owner when publication succeeds.

The browser edition supports HD/4K resize and sharpening, bulk enhancement (up to 20 photos), brush tint, lighting/color, centered crop, full-image resize, a small-spot background fill, a manual clone brush and masked reshape. Spot fill estimates nearby pixels and may blur large or complex objects. The clone brush copies from a user-selected clean area. Both are classical tools, not AI generation or a hidden-pixel recovery model.

`studio/` continues to serve the local Python variant, with optional ComfyUI generation. That backend cannot run on static hosting. New hosted tools live in `web/` and `aix-site/dist/`. Keep changes synchronized until a shared build step is added. None of the hosted browser tools call ComfyUI or HiDream.

## Local static smoke run

From the repository root:

```sh
python -m http.server 8767 --directory web
```

Open http://127.0.0.1:8767/ on the same machine. Run `node --check web/editor.js`, `node --check web/operations.js` and the image processing smoke script in the Site checkout (uses `@napi-rs/canvas`). The smoke script verifies image pixel changes and dimensions, but pointer/touch interactions should still be checked on an actual browser and phone.
