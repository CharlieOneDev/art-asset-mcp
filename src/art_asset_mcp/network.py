"""GET-only exact allowlist; DNS addresses validated and pinned at connection time."""

import asyncio
import ipaddress
import json
import re
import socket
import time
from urllib.parse import urlsplit

import httpx
from httpcore._backends.anyio import AnyIOBackend

UA = "ArtAssetMCP/0.1.0 (read-only asset discovery; Powered by Poly Haven)"
ID = r"[A-Za-z0-9_-]{1,100}"


class SafeError(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def allowed(url: str, image=False):
    u = urlsplit(url)
    if u.scheme != "https" or u.username or u.password or u.port not in (None, 443) or u.fragment:
        raise SafeError("blocked_url")
    if image:
        ok = u.hostname == "cdn.polyhaven.com" and re.fullmatch(
            r"/asset_img/(thumbs|renders)/" + ID + r"\.(png|jpg|webp)", u.path
        )
    else:
        ok = (
            u.hostname == "api.polyhaven.com"
            and re.fullmatch(r"/(assets|info/" + ID + r"|files/" + ID + r")", u.path)
        ) or (u.hostname == "api.sketchfab.com" and re.fullmatch(r"/v3/(search|models/[a-f0-9]{32})", u.path))
    if not ok:
        raise SafeError("blocked_url")
    return u


class PinnedBackend(AnyIOBackend):
    async def connect_tcp(self, host, port, timeout=None, local_address=None, socket_options=None):
        if isinstance(host, bytes):
            host = host.decode("ascii")
        if host not in {"api.polyhaven.com", "api.sketchfab.com", "cdn.polyhaven.com"} or port != 443:
            raise SafeError("blocked_host")
        answers = await asyncio.wait_for(
            asyncio.get_running_loop().getaddrinfo(host, port, type=socket.SOCK_STREAM), 5
        )
        addresses = list(dict.fromkeys(a[4][0] for a in answers))
        if not addresses or any(not ipaddress.ip_address(a).is_global for a in addresses):
            raise SafeError("blocked_dns")
        # httpcore retains the original hostname for TLS SNI and certificate verification.
        return await super().connect_tcp(addresses[0], port, timeout, local_address, socket_options)


class Network:
    def __init__(self, token=None, transport=None):
        if transport is None:
            transport = httpx.AsyncHTTPTransport(retries=0)
            transport._pool._network_backend = PinnedBackend()
        self.client = httpx.AsyncClient(
            transport=transport,
            trust_env=False,
            follow_redirects=False,
            timeout=httpx.Timeout(10),
            headers={"User-Agent": UA, "Accept-Encoding": "identity"},
        )
        self.token = token
        self.semaphore = asyncio.Semaphore(4)
        self.rate_lock = asyncio.Lock()
        self.last_request = 0.0

    async def close(self):
        await self.client.aclose()

    async def get(self, url, *, params=None, image=False):
        u = allowed(url, image)
        headers = {}
        if u.hostname == "api.sketchfab.com":
            if not self.token:
                raise SafeError("sketchfab_credentials_missing: set SKETCHFAB_API_TOKEN on the server")
            headers["Authorization"] = "Token " + self.token
        limit = 4 * 1024 * 1024 if image else 16 * 1024 * 1024

        async def fetch():
            async with self.semaphore:
                async with self.rate_lock:
                    await asyncio.sleep(max(0, 0.25 - (time.monotonic() - self.last_request)))
                    self.last_request = time.monotonic()
                async with self.client.stream("GET", url, params=params, headers=headers) as response:
                    if response.status_code == 429:
                        raise SafeError("upstream_rate_limited: retry later")
                    if response.status_code in (401, 403):
                        raise SafeError("upstream_access_denied")
                    if response.status_code != 200:
                        raise SafeError("upstream_http_" + str(response.status_code))
                    ct = response.headers.get("content-type", "").split(";")[0]
                    if image and ct not in {"image/png", "image/jpeg", "image/webp"}:
                        raise SafeError("invalid_image_type")
                    if not image and ct != "application/json":
                        raise SafeError("invalid_json_type")
                    if response.headers.get("content-encoding", "identity") != "identity":
                        raise SafeError("compressed_response_rejected")
                    chunks = bytearray()
                    async for chunk in response.aiter_bytes(65536):
                        chunks.extend(chunk)
                        if len(chunks) > limit:
                            raise SafeError("upstream_response_too_large")
                    if image:
                        return bytes(chunks)
                    try:
                        data = json.loads(chunks)
                        if not isinstance(data, dict):
                            raise ValueError()
                        return data
                    except (ValueError, RecursionError):
                        raise SafeError("invalid_json") from None

        try:
            return await asyncio.wait_for(fetch(), 20)
        except (httpx.HTTPError, OSError, TimeoutError):
            raise SafeError("upstream_network_error_or_timeout") from None
