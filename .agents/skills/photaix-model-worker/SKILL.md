---
name: photaix-model-worker
description: Complete PhotoAIX's free local model setup, worker adapters and inference verification. Use for Real-ESRGAN, LaMa, segmentation, face restoration or prompt-edit tools marked Needs model or awaiting a real run.
---

# Connect a model and prove it ran

1. Separate these states: control/routing present, adapter written, dependencies installed, weights available, real inference completed, output visually accepted. Intent recognition is only routing.
2. Identify the actual worker host and measured hardware. Keep the $0 paid-service budget: no paid API, rented GPU, trial or automatic paid fallback. Do not infer user hardware from the builder sandbox.
3. Inspect current adapters, graphs, node versions and API contracts. Do not invent a model identifier, node schema or endpoint from its label.
4. Use current primary documentation to select compatible free packages/weights and record exact versions, sources, integrity checks and licenses. Do not assume software and weight licenses are identical.
5. Build a reproducible setup path with expected downloads/disk use and user-visible destination. Store weights outside Git. Use isolated dependencies and avoid global package replacement.
6. Preflight worker health, authentication, required nodes, model filenames and input contracts before accepting a job.
7. Preserve existing ComfyUI object_info/system_stats/upload/prompt/history/view behavior. Keep credentials server-side, enforce HTTPS for authenticated remote endpoints, and retain redirect protections.
8. Upload normalized source plus same-size mask/reference inputs as required. Poll actual completion/errors, download valid output bytes, save them and return the app's result.
9. Run a real upscale and a real masked removal when the host supports them. Check unmasked preservation and actual output quality; retain source/output and redacted logs.
10. If execution is blocked, complete other independent features and give one precise setup action. Provide the worker code/manifest rather than a fake success or indefinite "Needs model" badge.

Never assume a hosted preview can reach the user's localhost. Preserve loopback restrictions unless proper private remote access is implemented. Treat free cloud sessions as optional and expiring. Do not expose an unauthenticated GPU endpoint. Keep background segmentation, expression changes and video as separate measured capabilities.
