---
name: photaix-enhance-export
description: Implement and validate PhotoAIX enhancement, image upscaling, tiled processing and PNG/JPEG/WebP exports. Use for worse or unchanged enhancement, wrong output sizes, sharpening controls or exports that differ from previews.
---

# Enhance actual pixels and export the result

1. Decode and orient the full-resolution source. Preserve it separately. Show native dimensions and export dimensions.
2. Keep quick resize/sharpen distinct from model-based upscaling. A bigger canvas or CSS transform is not model inference. Avoid processing a preview thumbnail.
3. Make strength controls change real parameters; bound sharpening/denoise to avoid clipping and halos. Compare at the same display scale and 100% crop. Do not use pixel difference alone as proof of quality.
4. Preserve aspect ratio, color and alpha. Label the exact longest-edge or scale target; do not silently treat arbitrary-size resampling as a model's native scale.
5. Delegate real upscale to a verified free local worker. Evaluate the existing Real-ESRGAN adapter and actual photo-model output before enabling it. Keep face restoration off by default with an original alternative.
6. For tiled inference, use overlaps/blending, bounded tile sizes and seam checks. On a confirmed memory error, reduce tile size and retry within a limit, preserving input/seed. Do not retry unrelated failures or submit duplicate completed jobs.
7. Encode PNG, JPEG and WebP through actual supported encoders. Verify MIME, extension and decoded file signature. Flatten transparency against an explicit background for JPEG; preserve it for formats that support alpha.
8. Download the validated processed blob. Reject zero-size, corrupt or unexpected-dimension results while retaining the prior image.
9. Process batches with per-item state; save completed outputs immediately and retry only failed items.

Prove with files: zero/low/high strength comparison; portrait and landscape dimensions; transparent input; real model output; tile seams; alpha; JPEG/WebP decode; batch containing a bad file. Record model version, parameters, elapsed time and input/output sizes. JPEG/WebP require no model worker.
