"""Build a random-weight checkpoint with the exact SD1.5 tensor layout.

Purpose: exercise a REAL ComfyUI install (graph validation, sampling, VAE,
SaveImage, history, /view, uploads) on machines where no real model can be
downloaded. Output images are noise; this proves the pipeline, not quality.

Run with ComfyUI's Python, from the ComfyUI directory:
    python /path/to/tools/make_synthetic_sd15.py models/checkpoints/synthetic-sd15.safetensors
"""
import sys

import torch
from safetensors.torch import save_file

TARGET = sys.argv[1]
sys.argv = sys.argv[:1] + ["--cpu"]  # comfy.cli_args parses argv at import
sys.path.insert(0, ".")
import comfy.options  # noqa: E402
comfy.options.enable_args_parsing()
from comfy.ldm.modules.diffusionmodules.openaimodel import UNetModel  # noqa: E402
from comfy.ldm.models.autoencoder import AutoencoderKL  # noqa: E402
import comfy.sd1_clip  # noqa: E402
import comfy.ops  # noqa: E402

UNET = {'use_checkpoint': False, 'image_size': 32, 'out_channels': 4, 'use_spatial_transformer': True,
        'legacy': False, 'adm_in_channels': None, 'in_channels': 4, 'model_channels': 320,
        'num_res_blocks': [2, 2, 2, 2], 'transformer_depth': [1, 1, 1, 1, 1, 1, 0, 0],
        'channel_mult': [1, 2, 4, 4], 'transformer_depth_middle': 1, 'use_linear_in_transformer': False,
        'context_dim': 768, 'num_heads': 8, 'num_head_channels': -1,
        'transformer_depth_output': [1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0],
        'use_temporal_attention': False, 'use_temporal_resblock': False}
DDCONFIG = {'double_z': True, 'z_channels': 4, 'resolution': 256, 'in_channels': 3, 'out_ch': 3, 'ch': 128,
            'ch_mult': [1, 2, 4, 4], 'num_res_blocks': 2, 'attn_resolutions': [], 'dropout': 0.0}


def fill(module):
    g = torch.Generator().manual_seed(0)
    out = {}
    for key, value in module.state_dict().items():
        if value.dtype.is_floating_point:
            if key.endswith("norm.weight") or ".norm" in key and key.endswith("weight") or "layer_norm" in key and key.endswith("weight"):
                value = torch.ones_like(value)
            elif key.endswith("bias"):
                value = torch.zeros_like(value)
            else:
                value = torch.randn(value.shape, generator=g) * 0.02
        out[key] = value.to(torch.float16) if value.dtype.is_floating_point else value
    return out


def main(target):
    sd = {}
    unet = UNetModel(**UNET, operations=comfy.ops.manual_cast, device="cpu")
    sd.update({"model.diffusion_model." + k: v for k, v in fill(unet).items()})
    del unet
    vae = AutoencoderKL(ddconfig=DDCONFIG, embed_dim=4)
    sd.update({"first_stage_model." + k: v for k, v in fill(vae).items()})
    del vae
    clip = comfy.sd1_clip.SDClipModel(device="cpu")
    for k, v in fill(clip).items():
        if k.startswith("transformer."):
            sd["cond_stage_model." + k] = v
    save_file({k: v.contiguous() for k, v in sd.items()}, target)
    print(f"wrote {target}: {len(sd)} tensors")


if __name__ == "__main__":
    main(TARGET)
