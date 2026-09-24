"""AIX Kaggle worker: Bearer-auth reverse proxy in front of a local ComfyUI.

ComfyUI itself has no request authentication, so it listens on 127.0.0.1 only
and this proxy is the only thing exposed through the tunnel.

- Every route requires `Authorization: Bearer <token>` (constant-time compare).
- The token comes from env AIX_WORKER_TOKEN (never logged, never written to output).
- The Authorization header is stripped before forwarding to ComfyUI.
- Upstream redirects are passed through unchanged (never followed); ComfyUI's
  contract routes do not redirect.
- WebSocket (/ws) is not proxied: the AIX editor polls /history.

Usage: AIX_WORKER_TOKEN=... python auth_proxy.py --listen 127.0.0.1 --port 8189 --upstream http://127.0.0.1:8188
"""
import argparse
import hmac
import logging
import os
import sys

from aiohttp import ClientSession, ClientTimeout, web

HOP_BY_HOP = {
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te",
    "trailers", "transfer-encoding", "upgrade", "host", "content-length", "authorization",
}
MAX_BODY = 64 * 1024 * 1024  # 64 MB upload ceiling

log = logging.getLogger("aix-auth-proxy")


def _authorized(request: web.Request, token: bytes) -> bool:
    header = request.headers.get("Authorization", "")
    scheme, _, value = header.partition(" ")
    if scheme.lower() != "bearer" or not value:
        return False
    return hmac.compare_digest(value.strip().encode(), token)


def build_app(upstream: str, token: str) -> web.Application:
    if not token or len(token) < 16:
        raise SystemExit("AIX_WORKER_TOKEN missing or shorter than 16 characters; refusing to start.")
    token_b = token.encode()
    upstream = upstream.rstrip("/")

    async def on_startup(app):
        app["session"] = ClientSession(timeout=ClientTimeout(total=600), auto_decompress=False)

    async def on_cleanup(app):
        await app["session"].close()

    async def handler(request: web.Request) -> web.StreamResponse:
        if not _authorized(request, token_b):
            log.warning("401 %s %s from %s", request.method, request.path, request.remote)
            return web.json_response({"error": "unauthorized"}, status=401,
                                     headers={"WWW-Authenticate": 'Bearer realm="aix-worker"'})
        if request.path == "/ws":
            return web.json_response({"error": "websocket not supported; poll /history"}, status=404)
        body = await request.read()
        headers = {k: v for k, v in request.headers.items() if k.lower() not in HOP_BY_HOP}
        url = upstream + request.rel_url.path_qs
        try:
            async with request.app["session"].request(
                request.method, url, headers=headers, data=body if body else None,
                allow_redirects=False,
            ) as up:
                resp = web.StreamResponse(status=up.status)
                for k, v in up.headers.items():
                    if k.lower() not in HOP_BY_HOP:
                        resp.headers[k] = v
                await resp.prepare(request)
                async for chunk in up.content.iter_chunked(64 * 1024):
                    await resp.write(chunk)
                await resp.write_eof()
                log.info("%s %s -> %s", request.method, request.path, up.status)
                return resp
        except Exception as exc:  # upstream down / timeout
            log.error("upstream error %s %s: %s", request.method, request.path, exc)
            return web.json_response({"error": "worker upstream unavailable", "detail": str(exc)}, status=502)

    app = web.Application(client_max_size=MAX_BODY)
    app.on_startup.append(on_startup)
    app.on_cleanup.append(on_cleanup)
    app.router.add_route("*", "/{tail:.*}", handler)
    return app


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--listen", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8189)
    p.add_argument("--upstream", default="http://127.0.0.1:8188")
    a = p.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stdout)
    app = build_app(a.upstream, os.environ.get("AIX_WORKER_TOKEN", ""))
    web.run_app(app, host=a.listen, port=a.port, access_log=None)


if __name__ == "__main__":
    main()
