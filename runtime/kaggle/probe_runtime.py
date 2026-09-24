"""Measure the Kaggle session: GPU, VRAM, RAM, disk, CPU, framework versions, network, limits.
Writes JSON to argv[1] (default runtime_probe.json). No secrets are read or written."""
import json
import os
import platform
import shutil
import subprocess
import sys
import time
import urllib.request


def sh(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception as e:
        return f"error: {e}"


def meminfo():
    d = {}
    for line in open("/proc/meminfo"):
        k, v = line.split(":", 1)
        if k in ("MemTotal", "MemAvailable", "SwapTotal"):
            d[k] = round(int(v.split()[0]) / 1024 / 1024, 1)
    return d


def disk(path):
    try:
        u = shutil.disk_usage(path)
        return {"total_gb": round(u.total / 1e9, 1), "free_gb": round(u.free / 1e9, 1)}
    except Exception as e:
        return str(e)


def net(url):
    t = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=15) as r:
            return {"ok": True, "status": r.status, "ms": int((time.time() - t) * 1000)}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}


r = {
    "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "python": sys.version.split()[0],
    "platform": platform.platform(),
    "cpu_count": os.cpu_count(),
    "cpu_model": sh("grep -m1 'model name' /proc/cpuinfo | cut -d: -f2"),
    "ram_gb": meminfo(),
    "cgroup_mem_limit_gb": sh("cat /sys/fs/cgroup/memory.max 2>/dev/null || cat /sys/fs/cgroup/memory/memory.limit_in_bytes 2>/dev/null"),
    "nvidia_smi": sh("nvidia-smi --query-gpu=index,name,memory.total,memory.free,driver_version,compute_cap --format=csv,noheader"),
    "cuda_version_smi": sh("nvidia-smi | grep -o 'CUDA Version: [0-9.]*'"),
    "disk": {p: disk(p) for p in ("/", "/kaggle/working", "/kaggle/temp", "/tmp") if os.path.exists(p)},
    "kaggle_env": {k: v for k, v in os.environ.items() if k.startswith("KAGGLE_") and "TOKEN" not in k and "KEY" not in k and "SECRET" not in k},
    "network": {u: net(u) for u in ("https://huggingface.co", "https://github.com", "https://pypi.org")},
}
try:
    import torch
    r["torch"] = {"version": torch.__version__, "cuda": torch.version.cuda, "cudnn": torch.backends.cudnn.version(),
                  "cuda_available": torch.cuda.is_available(),
                  "devices": [{"name": torch.cuda.get_device_name(i),
                               "vram_gb": round(torch.cuda.get_device_properties(i).total_memory / 1e9, 2),
                               "capability": ".".join(map(str, torch.cuda.get_device_capability(i))),
                               "bf16_supported": torch.cuda.is_bf16_supported() if i == 0 else None}
                              for i in range(torch.cuda.device_count())]}
    r["torch"]["arch_list"] = torch.cuda.get_arch_list() if torch.cuda.is_available() else []
except Exception as e:
    r["torch"] = f"error: {e}"
r["session_limits_documented"] = ("Kaggle docs: 12h max per GPU session, weekly GPU quota (~30h, varies), "
                                  "/kaggle/working output capped ~20GB; no inbound ports - tunnel required. "
                                  "Verify current quota in Settings > Accelerator.")
out = sys.argv[1] if len(sys.argv) > 1 else "runtime_probe.json"
json.dump(r, open(out, "w"), indent=2)
print(json.dumps(r, indent=2))
