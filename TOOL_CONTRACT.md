# Composable tools

Each feature is an independent tool with a stable ID, input contract, output format, backend executor, UI, and acceptance tests. A small site selects only implemented tools through `STUDIO_SITE_CONFIG=path/to/site.json` (see `site.example.json`). `GET /api/tools` exposes its enabled tools. An unknown tool ID rejects the config at startup; a request for an unimplemented mode rejects at the API. **Only `txt2img` is implemented today.**

## Architecture

```text
Site configuration → tool registry → browser controls → API job
                                          → ComfyUI adapter → GPU service
                                          → saved output → browser result
```

The browser and API can run on a modest machine while ComfyUI runs elsewhere, connected over an SSH tunnel to its loopback port. Do not expose the ComfyUI service or this development API directly to the public internet.

## Phone app path

The mobile-responsive browser shell has a web app manifest and can later be installed from a secure HTTPS origin. A phone cannot reach this loopback-only development server across the internet. For personal use, a private tunnel or private reverse proxy avoids a public login system; see [SOLO_SETUP.md](SOLO_SETUP.md). Public deployment would require authentication, HTTPS, CSRF protection, upload limits, and controlled access to output media. Native iOS/Android packaging can reuse the same API after the mobile web flow is proven. There is no offline generation mode.

## Adding a tool

1. Define its ID, name, input type, output format, and parameters in `studio/tools.py`.
2. Implement its validation, workflow adapter, submission, result storage, and job metadata. Keep the existing job fields and routes stable; add fields for new inputs and outputs.
3. Add a UI that appears **only when the tool is enabled** and uses its real API path. A tool must not appear in `REGISTRY` until its end-to-end path exists.
4. Add fake-provider integration tests, then run the workflow against a real ComfyUI install and compatible model before claiming the feature works.
5. List its ID in a site JSON config. Different sites can combine existing modules, for example enhancement + inpainting or object removal + enlargement, once those modules pass their tests.

Potential modules: `enhance`, `upscale`, `inpaint`, `remove-object`, `img2img`, and video tools. Model dependencies and expected hardware must be specified by each module. A regular image resize must not be labeled AI enhancement. Video needs its own job duration and output handling.
