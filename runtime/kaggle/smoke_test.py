"""AIX Kaggle worker smoke test - exercises the exact ComfyUI contract the AIX editor uses.

Stdlib only. Runs against the PUBLIC HTTPS URL so it proves tunnel + auth + inference:
  1. negative auth: no header -> 401, wrong token -> 401
  2. GET /system_stats, GET /object_info (nodes + model filenames from the workflow present)
  3. POST /upload/image (multipart image, type=input, overwrite=false)
  4. substitute bindings.image / bindings.prompt / bindings.seed into the API graph
  5. POST /prompt {prompt, client_id} -> prompt_id
  6. poll GET /history/{prompt_id} until outputs or execution error
  7. GET /view?filename&subfolder&type=output -> PNG bytes, saved to --out
  8. writes result JSON (timings, dims, ids). The token is read from env and never written.

Usage: AIX_WORKER_TOKEN=... python smoke_test.py --base https://x.trycloudflare.com \
         --workflow kaggle-edit.json --image in.png --prompt "..." --seed 42 --out results/
"""
import argparse
import copy
import json
import os
import struct
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # the AIX editor refuses authenticated redirects; so do we
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def call(base, path, token=None, data=None, headers=None, method=None, timeout=120):
    h = dict(headers or {})
    if token is not None:
        h["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(base.rstrip("/") + path, data=data, headers=h, method=method)
    try:
        with OPENER.open(req, timeout=timeout) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), dict(e.headers or {})


def multipart(fields, file_field, filename, file_bytes, ctype):
    b = uuid.uuid4().hex
    parts = []
    for k, v in fields.items():
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    parts.append(
        f'--{b}\r\nContent-Disposition: form-data; name="{file_field}"; filename="{filename}"\r\n'
        f"Content-Type: {ctype}\r\n\r\n".encode() + file_bytes + b"\r\n")
    parts.append(f"--{b}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={b}"


def png_size(b):
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--workflow", required=True)
    ap.add_argument("--image", required=True)
    ap.add_argument("--prompt", default="Change the hair color to red. Keep the face, expression, pose, clothing and background unchanged.")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="results")
    ap.add_argument("--timeout", type=int, default=900)
    a = ap.parse_args()
    token = os.environ.get("AIX_WORKER_TOKEN", "")
    os.makedirs(a.out, exist_ok=True)
    wf = json.load(open(a.workflow))
    report = {"base_url": a.base, "workflow": a.workflow, "workflow_name": wf.get("name"),
              "prompt": a.prompt, "seed": a.seed, "checks": {}}
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        report["checks"][name] = {"pass": bool(cond), "detail": detail}
        print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))
        ok = ok and bool(cond)
        return cond

    # 1. auth must be enforced
    s, _, _ = call(a.base, "/system_stats")
    check("auth_missing_header_401", s == 401, f"status={s}")
    s, _, _ = call(a.base, "/system_stats", token="wrong-" + uuid.uuid4().hex)
    check("auth_wrong_token_401", s == 401, f"status={s}")

    # 2. health + node/model availability
    s, body, _ = call(a.base, "/system_stats", token=token)
    if check("system_stats_200", s == 200, f"status={s}"):
        report["system_stats"] = json.loads(body)
    s, body, _ = call(a.base, "/object_info", token=token, timeout=300)
    check("object_info_200", s == 200, f"status={s}")
    info = json.loads(body) if s == 200 else {}
    missing_nodes = sorted({n["class_type"] for n in wf["graph"].values()} - set(info))
    check("workflow_nodes_installed", not missing_nodes, f"missing={missing_nodes}")
    missing_models = []
    for nid, node in wf["graph"].items():
        spec = info.get(node["class_type"], {}).get("input", {})
        allinp = {**spec.get("required", {}), **spec.get("optional", {})}
        if node["class_type"] == "LoadImage":
            continue  # bound at runtime to the uploaded file
        for k, v in node["inputs"].items():
            choices = allinp.get(k, [None])[0]
            if isinstance(v, str) and isinstance(choices, list) and v not in choices:
                missing_models.append(f"{node['class_type']}.{k}={v}")
    check("workflow_models_installed", not missing_models, f"missing={missing_models}")

    # 3. upload
    img = open(a.image, "rb").read()
    ext = os.path.splitext(a.image)[1].lower()
    ctype = "image/png" if ext == ".png" else "image/jpeg"
    data, ct = multipart({"type": "input", "overwrite": "false"}, "image", "aix-smoke" + ext, img, ctype)
    s, body, _ = call(a.base, "/upload/image", token=token, data=data, headers={"Content-Type": ct}, method="POST")
    if not check("upload_image_200", s == 200, f"status={s} body={body[:200]!r}"):
        return finish(report, a, ok)
    up = json.loads(body)
    input_name = up["name"] if not up.get("subfolder") else f"{up['subfolder']}/{up['name']}"
    report["uploaded_name"] = input_name

    # 4. bind
    graph = copy.deepcopy(wf["graph"])
    for key, value in (("image", input_name), ("prompt", a.prompt), ("seed", a.seed)):
        nid, field = wf["bindings"][key]
        graph[nid]["inputs"][field] = value
    check("output_node_is_saveimage", graph[wf["output_node"]]["class_type"] == "SaveImage")

    # 5. submit
    client_id = str(uuid.uuid4())
    t0 = time.time()
    s, body, _ = call(a.base, "/prompt", token=token, method="POST",
                      data=json.dumps({"prompt": graph, "client_id": client_id}).encode(),
                      headers={"Content-Type": "application/json"})
    if not check("prompt_submit_200", s == 200, f"status={s} body={body[:300]!r}"):
        return finish(report, a, ok)
    pid = json.loads(body)["prompt_id"]
    report["prompt_id"] = pid

    # 6. poll
    hist = None
    while time.time() - t0 < a.timeout:
        s, body, _ = call(a.base, f"/history/{pid}", token=token)
        if s == 200:
            h = json.loads(body).get(pid)
            if h:
                st = h.get("status", {})
                if st.get("status_str") == "error":
                    report["execution_error"] = st
                    break
                if h.get("outputs", {}).get(wf["output_node"]):
                    hist = h
                    break
        time.sleep(3)
    elapsed = round(time.time() - t0, 1)
    report["elapsed_seconds_submit_to_history"] = elapsed
    if not check("history_completed", hist is not None, f"elapsed={elapsed}s"):
        return finish(report, a, ok)
    msgs = hist.get("status", {}).get("messages", [])
    for m in msgs:
        if m and m[0] == "execution_start":
            report["exec_start_ms"] = m[1].get("timestamp")
        if m and m[0] == "execution_success":
            report["exec_success_ms"] = m[1].get("timestamp")

    # 7. download
    im = hist["outputs"][wf["output_node"]]["images"][0]
    q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
    s, body, hdr = call(a.base, "/view?" + q, token=token)
    size = png_size(body) if s == 200 else None
    check("view_png_200", s == 200 and size is not None, f"status={s} bytes={len(body)} size={size}")
    if s == 200:
        out_path = os.path.join(a.out, "output_" + im["filename"].split("/")[-1])
        open(out_path, "wb").write(body)
        report["output_file"] = out_path
        report["output_size_wh"] = size

    # queue delete endpoint reachable (contract route; deleting a finished id is a no-op)
    s, _, _ = call(a.base, "/queue", token=token, method="POST",
                   data=json.dumps({"delete": [pid]}).encode(), headers={"Content-Type": "application/json"})
    check("queue_delete_200", s == 200, f"status={s}")
    return finish(report, a, ok)


def finish(report, a, ok):
    report["all_passed"] = ok
    p = os.path.join(a.out, "smoke_report.json")
    json.dump(report, open(p, "w"), indent=2)
    print("report ->", p, "| ALL PASSED" if ok else "| FAILURES PRESENT")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
