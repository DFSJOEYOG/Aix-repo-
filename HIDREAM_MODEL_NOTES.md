# HiDream model notes

The shared April 2025 video covers **HiDream-I1**, the team's text-to-image model. The official [HiDream-I1 repository](https://github.com/HiDream-ai/HiDream-I1) offers Full (50 steps), Dev (28) and Fast (16). Its published inference setup requires substantial GPU resources and a Llama 3.1 text encoder with separately accepted model terms. The browser editor's CPU filters do not run HiDream.

For prompt-led edits to an existing photo, the team's [HiDream-E1 repository](https://github.com/HiDream-ai/HiDream-E1) is the more relevant family; I1 is a generation model. The local API now has a separate HiDream-E1.1 adapter, with a fake model integration test. The real model has not been run in this environment, and the hosted static site still has no AI backend. See [HIDREAM_LOCAL_SETUP.md](HIDREAM_LOCAL_SETUP.md). The existing ComfyUI branch has a checkpoint-based txt2img adapter intended for compatible SD checkpoints; pointing that generic graph at HiDream weights will not work without a compatible workflow/loader.

Before selling model editing: verify the exact CUDA GPU and VRAM, install the official E1.1 model and its Llama text encoder, test edits with real photos, inspect output quality, and connect a secured worker to the phone site. No model weights are stored in Git. Do not install large model dependencies on the 6 GB RAM / integrated-graphics laptop.
