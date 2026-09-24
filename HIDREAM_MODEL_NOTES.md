# HiDream model notes

The shared April 2025 video covers **HiDream-I1**, the team's text-to-image model. The official [HiDream-I1 repository](https://github.com/HiDream-ai/HiDream-I1) offers Full (50 steps), Dev (28) and Fast (16). Its published inference setup requires substantial GPU resources and a Llama 3.1 text encoder with separately accepted model terms. The browser editor's CPU filters do not run HiDream.

For prompt-led edits to an existing photo, the team's [HiDream-E1 repository](https://github.com/HiDream-ai/HiDream-E1) is the more relevant family; I1 is a generation model. A GPU worker and a tested inference API are needed before either can be offered as a working button on the site. The existing ComfyUI branch has a checkpoint-based txt2img adapter intended for compatible SD checkpoints; pointing that generic graph at HiDream weights will not work without a compatible workflow/loader.

Suggested integration sequence after the browser edit flow is tested: verify the exact GPU model and VRAM of the generation worker, choose I1 Fast for generation or E1 for prompt-led editing, review current weight licensing and required text-encoder access, build a dedicated adapter, verify on a real model, then enable the UI tool. No model weights are stored in Git. Do not install large model dependencies on the 6 GB RAM / integrated-graphics laptop.
