# HiDream E1.1 local photo editing

The linked HiDream-I1 video teaches text-to-image generation. Editing an uploaded photo uses the official [HiDream-E1 repository](https://github.com/HiDream-ai/HiDream-E1), whose E1.1 model accepts direct edit instructions. The editor exposes it only in the local `/generation` page when the AI tool is configured. The hosted static site cannot reach a model on your computer by itself.

## On a computer with an NVIDIA CUDA GPU

Install Python and Git; run `nvidia-smi` first. If it is unavailable, this setup will not execute E1.1 locally. Model downloads are large. Use a machine with enough GPU memory and disk space; no model has been installed or tested on your computer by this repository.

Open PowerShell and work in a directory with sufficient free space:

```powershell
git clone https://github.com/HiDream-ai/HiDream-E1.git
cd HiDream-E1
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -U flash-attn --no-build-isolation
python -m pip install -U git+https://github.com/huggingface/diffusers.git
python -m pip install -U huggingface_hub
hf auth login
```

Follow the official repository's CUDA/PyTorch installation guidance if those dependencies need GPU-specific wheels. Accept access terms for [Meta Llama 3.1 8B Instruct](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct) on the Hugging Face account used with `hf auth login`. Download the editing weights so the official script can open its local safetensor index:

```powershell
hf download HiDream-ai/HiDream-E1-1 --local-dir .\models\HiDream-E1-1
```

The official E1.1 script also loads HiDream-I1-Full and the Llama text encoder. Hugging Face downloads these when the model starts. First run can take time and may fail if access is missing. To smoke-test the upstream model before using our API, edit `input_image_path` and `instruction` in `inference_e1_1.py` and run `python inference_e1_1.py`; confirm it creates a result image.

From the same activated Python environment, go to this AIX repository and start its local API:

```powershell
$env:HIDREAM_E1_DIR = (Resolve-Path ..\HiDream-E1).Path
$env:HIDREAM_E1_MODEL_DIR = (Resolve-Path ..\HiDream-E1\models\HiDream-E1-1).Path
python -m pip install -r requirements.txt
python -m studio
```

Open `http://127.0.0.1:8765/generation`, choose **HiDream-E1.1 edit (GPU)**, upload a PNG or JPEG, enter a direct instruction such as “change the hair color to red,” and submit. The result is saved in local job history. `/api/health` reports whether required local files and CUDA are present, not whether model weights have successfully loaded or edits are visually good. The first edit initializes the model. Model errors appear as a failed job. The editor retains input and output files in `data/` until manually removed.

This integration is a real call to the official E1.1 inference code, but it has only been exercised with a fake model here. A real CUDA GPU, model downloads, and visual inspection of real edits are still required before this tool can be described as working for customers. E1.1 is prompt editing, not masked inpainting; its output is generated at about 1 megapixel and resized to the input dimensions by the official code. A 4K output dimension is not proof of genuine 4K detail.
