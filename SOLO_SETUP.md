# Personal-use deployment path

This project currently binds to `127.0.0.1` and serves one user's browser. It has no user accounts or remote access control. For a personal workflow, keep the app private and connect a phone through a trusted private tunnel or private reverse proxy to the local loopback service. Do not expose port 8765 or ComfyUI directly on the open internet.

The UI/API and GPU worker can run on different machines; `COMFYUI_URL` points at the worker through a private tunnel. If your main computer is off, a phone cannot reach an app running on it. An always-on machine can host the lightweight API while the GPU worker runs only for jobs.

The interface/API machine and the GPU worker can be separate devices. Evaluate the actual worker's GPU and memory before installing models or paying for a rental. Keep personal device specifications out of public repository documentation.

The responsive UI includes a web app manifest for later installation from an appropriate secure origin. This is **not yet a remotely available or installed phone app**. Once real tools work and the private connection is tested on the phone, a native wrapper can be considered if phone-specific features justify it.
