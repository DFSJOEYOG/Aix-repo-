"""Persistent local generation queue."""
import json
import sqlite3
import threading
import time
import uuid

ENHANCE_LOCK = threading.Lock()
from pathlib import Path

from .comfy import ComfyError


class JobStore:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        (self.directory / "images").mkdir(exist_ok=True)
        (self.directory / "inputs").mkdir(exist_ok=True)
        self.db_path = self.directory / "studio.sqlite3"
        self.lock = threading.RLock()
        with self.connection() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY, state TEXT NOT NULL, params TEXT NOT NULL,
                checkpoint TEXT NOT NULL, prompt_id TEXT, error TEXT,
                image_path TEXT, created_at REAL NOT NULL, updated_at REAL NOT NULL
            )""")
            # Jobs from a previous process cannot be polled by that process.
            db.execute("UPDATE jobs SET state='failed', error='Studio restarted before this job finished', updated_at=? WHERE state IN ('queued','running')", (time.time(),))

    def connection(self):
        db = sqlite3.connect(self.db_path, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    def create(self, params, checkpoint, input_image=None):
        job_id = str(uuid.uuid4())
        now = time.time()
        if input_image is not None:
            raw, extension = input_image
            (self.directory / "inputs" / f"{job_id}{extension}").write_bytes(raw)
        with self.lock, self.connection() as db:
            db.execute("INSERT INTO jobs (id,state,params,checkpoint,created_at,updated_at) VALUES (?,?,?,?,?,?)",
                       (job_id, "queued", json.dumps(params), checkpoint, now, now))
        return self.get(job_id)

    def update(self, job_id, state, **fields):
        allowed = {"prompt_id", "error", "image_path"}
        if set(fields) - allowed:
            raise ValueError("Invalid job field")
        assignments = ["state=?", "updated_at=?"] + [f"{key}=?" for key in fields]
        values = [state, time.time(), *fields.values(), job_id]
        with self.lock, self.connection() as db:
            db.execute(f"UPDATE jobs SET {', '.join(assignments)} WHERE id=?", values)

    def get(self, job_id):
        with self.lock, self.connection() as db:
            row = db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        return self._serialize(row) if row else None

    def list(self):
        with self.lock, self.connection() as db:
            rows = db.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT 100").fetchall()
        return [self._serialize(row) for row in rows]

    @staticmethod
    def _serialize(row):
        input_url = (f"/api/jobs/{row['id']}/input" if json.loads(row["params"]).get("mode") in ("img2img", "ai_edit", "enhance", "adjust") else None)
        return {"id": row["id"], "state": row["state"], "params": json.loads(row["params"]),
                "checkpoint": row["checkpoint"], "prompt_id": row["prompt_id"],
                "error": row["error"], "image_url": f"/api/images/{row['id']}" if row["image_path"] else None,
                "input_url": input_url,
                "created_at": row["created_at"], "updated_at": row["updated_at"]}

    def image(self, job_id):
        with self.lock, self.connection() as db:
            row = db.execute("SELECT image_path FROM jobs WHERE id=?", (job_id,)).fetchone()
        if not row or not row["image_path"]:
            return None
        # Only paths formed from UUIDs by this application are opened.
        return (self.directory / "images" / f"{job_id}.png").read_bytes()

    def input_image(self, job_id):
        job = self.get(job_id)
        if not job or job["params"].get("mode") not in ("img2img", "ai_edit", "enhance", "adjust"):
            return None
        extension = job["params"]["input_extension"]
        return (self.directory / "inputs" / f"{job_id}{extension}").read_bytes(), extension


def start_job(store, comfy, checkpoint, params, timeout=300, input_image=None, hidream=None):
    job = store.create(params, params.get("engine", "cpu-lanczos-unsharp") if params.get("mode") in ("enhance", "adjust", "ai_edit") else checkpoint, input_image)
    threading.Thread(target=_run, args=(store, comfy, job["id"], checkpoint, params, timeout, hidream), daemon=True).start()
    return job


def _run(store, comfy, job_id, checkpoint, params, timeout, hidream=None):
    try:
        if params.get("mode") == "ai_edit":
            store.update(job_id, "running")
            raw, _ = store.input_image(job_id)
            data = hidream.edit(raw, params["prompt"], params["seed"])
            if len(data) > 30 * 1024 * 1024 or not data.startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError("HiDream returned an invalid or oversized PNG")
            target = store.directory / "images" / f"{job_id}.png"
            target.write_bytes(data)
            store.update(job_id, "completed", image_path=target.name)
            return
        if params.get("mode") in ("enhance", "adjust"):
            from .enhance import enhance
            # Process one full-resolution photo at a time to bound working memory.
            with ENHANCE_LOCK:
                store.update(job_id, "running")
                raw, _ = store.input_image(job_id)
                if params["mode"] == "enhance":
                    data = enhance(raw, params["target"], params["strength"])
                else:
                    from .adjust import adjust
                    data = adjust(raw, params)
                target = store.directory / "images" / f"{job_id}.png"
                target.write_bytes(data)
                store.update(job_id, "completed", image_path=target.name)
            return
        store.update(job_id, "running")
        input_filename = None
        if params.get("mode") == "img2img":
            raw, extension = store.input_image(job_id)
            input_filename = comfy.upload_image(raw, f"{job_id}{extension}")
        prompt_id = comfy.submit(params, checkpoint, job_id, input_filename)
        store.update(job_id, "running", prompt_id=prompt_id)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            history = comfy.history(prompt_id)
            if history:
                status = history.get("status", {})
                if status.get("status_str") == "error" or status.get("completed") is False:
                    raise ComfyError(f"Generation failed: {status.get('messages', [])}")
                images = [image for node in history.get("outputs", {}).values()
                          for image in node.get("images", []) if image.get("type") == "output"]
                if not images:
                    raise ComfyError("ComfyUI finished without an output image")
                data = comfy.output(images[0])
                if len(data) > 30 * 1024 * 1024 or not data.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ComfyError("ComfyUI returned an invalid or oversized PNG")
                target = store.directory / "images" / f"{job_id}.png"
                target.write_bytes(data)
                store.update(job_id, "completed", image_path=target.name)
                return
            time.sleep(0.75)
        raise ComfyError(f"ComfyUI generation timed out after {timeout} seconds")
    except Exception as exc:
        store.update(job_id, "failed", error=str(exc)[:2000])
