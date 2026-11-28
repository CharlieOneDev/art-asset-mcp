"""Official API adapters. No binary asset endpoints are reachable."""

import asyncio
import re
import time
from typing import Protocol
from urllib.parse import urlsplit

from .models import Asset, Filters
from .network import Network, SafeError, allowed


def clean(value, limit=2000):
    if not isinstance(value, str):
        return None
    return "".join(
        c for c in value if c >= " " and c not in "\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
    )[:limit]


def strings(value):
    if not isinstance(value, (list, dict)):
        return None
    return [clean(v, 100) for v in list(value)[:40] if isinstance(v, str)]


def public_link(value, hosts):
    if not isinstance(value, str) or len(value) > 2000:
        return None
    try:
        u = urlsplit(value)
        if (
            u.scheme == "https"
            and u.hostname in hosts
            and not u.username
            and not u.password
            and u.port in (None, 443)
        ):
            return value
    except ValueError:
        pass
    return None


def poly_preview(value, asset_id):
    if not value:
        return None
    try:
        u = allowed(value, image=True)
        if u.path.rsplit("/", 1)[1].rsplit(".", 1)[0] != asset_id:
            return None
        return value
    except (SafeError, ValueError):
        return None


class Provider(Protocol):
    async def search(self, query: str, filters: Filters) -> tuple[list[Asset], bool]: ...
    async def details(self, asset_id: str) -> Asset: ...


class PolyHaven:
    def __init__(self, net: Network):
        self.net = net
        self.catalog = None
        self.expires = 0
        self.lock = asyncio.Lock()

    async def records(self):
        async with self.lock:
            if self.catalog is None or time.monotonic() > self.expires:
                self.catalog = await self.net.get("https://api.polyhaven.com/assets")
                self.expires = time.monotonic() + 300
            return self.catalog

    def normalize(self, uid, d):
        preview = poly_preview(d.get("thumbnail_url"), uid)
        dims = d.get("dimensions")
        # Preserve raw dimensions: no unit is invented from the array alone.
        a = Asset(
            source="polyhaven",
            asset_id=uid,
            name=clean(d.get("name"), 200),
            description=clean(d.get("description")),
            asset_type={0: "hdri", 1: "texture", 2: "model"}.get(d.get("type")),
            author=strings(d.get("authors")),
            license="CC0",
            license_url="https://creativecommons.org/publicdomain/zero/1.0/",
            asset_url="https://polyhaven.com/a/" + uid,
            preview_urls=[preview] if preview else None,
            texture_resolution=d.get("max_resolution"),
            polygon_count=d.get("polycount"),
            dimensions={"values": dims, "unit": None} if isinstance(dims, list) else None,
            categories=strings(d.get("categories")),
            tags=strings(d.get("tags")),
            attributes={
                clean(k, 80): (
                    [clean(x, 80) for x in v[:10] if isinstance(x, str)]
                    if isinstance(v, list)
                    else clean(v, 100)
                )
                for k, v in list(d.get("attributes", {}).items())[:20]
            }
            if isinstance(d.get("attributes"), dict)
            else None,
        )
        if isinstance(d.get("category"), str):
            a.categories = list(dict.fromkeys((a.categories or []) + [clean(d["category"], 200)]))
        a.verified_metadata.update(
            license="https://polyhaven.com/license", license_url="https://polyhaven.com/license"
        )
        return a.finish("https://api.polyhaven.com/assets#" + uid)

    async def search(self, query, filters):
        records = await self.records()
        return [
            self.normalize(uid, d)
            for uid, d in records.items()
            if re.fullmatch(r"[A-Za-z0-9_-]{1,100}", uid) and isinstance(d, dict)
        ], False

    async def details(self, asset_id):
        records = await self.records()
        if asset_id not in records:
            raise SafeError("asset_not_found")
        a = self.normalize(asset_id, records[asset_id])
        # /files returns JSON metadata only; returned download URLs are never fetched or exposed.
        files = await self.net.get("https://api.polyhaven.com/files/" + asset_id)
        formats, resolutions, maps = set(), set(), set()

        def walk(node, path=(), depth=0):
            if not isinstance(node, dict) or depth > 8:
                return
            if "url" in node:
                if path and path[-1] in {
                    "blend",
                    "fbx",
                    "gltf",
                    "glb",
                    "obj",
                    "usd",
                    "usdz",
                    "exr",
                    "hdr",
                    "jpg",
                    "png",
                    "tif",
                    "tiff",
                }:
                    formats.add(path[-1])
                for key in path:
                    if re.fullmatch(r"\d{1,2}k", key):
                        resolutions.add(int(key[:-1]) * 1024)
                if len(path) >= 3 and re.fullmatch(r"\d{1,2}k", path[1]):
                    maps.add(path[0])
            for k, v in node.items():
                if k not in {"include", "url"}:
                    walk(v, path + (k,), depth + 1)

        walk(files)
        a.available_formats = sorted(formats) or None
        if resolutions:
            a.texture_resolution = sorted(resolutions)
        a.texture_maps = sorted(maps) if a.asset_type == "texture" and maps else None
        a.downloadable = True if formats else None
        for k in ("available_formats", "texture_resolution", "texture_maps", "downloadable"):
            if getattr(a, k) is not None:
                a.verified_metadata[k] = "https://api.polyhaven.com/files/" + asset_id
        return a.finish("https://api.polyhaven.com/assets#" + asset_id)


class Sketchfab:
    def __init__(self, net: Network):
        self.net = net

    def normalize(self, uid, d):
        user, license = d.get("user") or {}, d.get("license") or {}
        images = (d.get("thumbnails") or {}).get("images") or []
        # Links only until image redistribution terms have been verified.
        urls = [
            public_link(x.get("url"), {"media.sketchfab.com"}) for x in images[:10] if isinstance(x, dict)
        ]
        animation = d.get("animationCount")
        a = Asset(
            source="sketchfab",
            asset_id=uid,
            name=clean(d.get("name"), 200),
            description=clean(d.get("description")),
            asset_type="model",
            author=[clean(user.get("displayName") or user.get("username"), 200)]
            if user.get("displayName") or user.get("username")
            else None,
            license=clean(license.get("label") or license.get("slug"), 100),
            license_url=public_link(license.get("url"), {"creativecommons.org", "sketchfab.com"}),
            asset_url="https://sketchfab.com/3d-models/" + uid,
            preview_urls=list(dict.fromkeys(x for x in urls if x)) or None,
            polygon_count=d.get("faceCount"),
            downloadable=d.get("isDownloadable"),
            animated=(animation > 0) if type(animation) is int else None,
            tags=[
                clean(t["name"], 100)
                for t in d.get("tags", [])[:40]
                if isinstance(t, dict) and isinstance(t.get("name"), str)
            ]
            or None,
            categories=[
                clean(t.get("slug") or t.get("name"), 100)
                for t in d.get("categories", [])[:40]
                if isinstance(t, dict) and (t.get("slug") or t.get("name"))
            ]
            or None,
        )
        # Neither animation count nor category proves the model is rigged.
        return a.finish("https://api.sketchfab.com/v3/models/" + uid)

    async def search(self, query, filters):
        if not self.net.token:
            raise SafeError("sketchfab_credentials_missing: set SKETCHFAB_API_TOKEN on the server")
        if filters.asset_type and filters.asset_type != "model":
            return [], False
        params = {"type": "models", "q": query, "count": 24}
        if filters.categories:
            params["categories"] = ",".join(filters.categories)
        if filters.tags:
            params["tags"] = ",".join(filters.tags)
        if filters.downloadable is not None:
            params["downloadable"] = str(filters.downloadable).lower()
        result = []
        more = False
        # Bounded candidate window; never follow arbitrary upstream next URLs.
        for _ in range(3):
            d = await self.net.get("https://api.sketchfab.com/v3/search", params=params)
            for row in d.get("results", [])[:24]:
                uid = row.get("uid", "")
                if re.fullmatch("[a-f0-9]{32}", uid):
                    a = self.normalize(uid, row)
                    a.verified_metadata = {
                        k: "https://api.sketchfab.com/v3/search" for k in a.verified_metadata
                    }
                    result.append(a)
            cursor = (d.get("cursors") or {}).get("next")
            more = bool(d.get("next"))
            if not isinstance(cursor, str) or len(cursor) > 300 or not cursor:
                break
            params["cursor"] = cursor
        return result, more

    async def details(self, asset_id):
        if not re.fullmatch("[a-f0-9]{32}", asset_id):
            raise SafeError("invalid_sketchfab_id")
        d = await self.net.get("https://api.sketchfab.com/v3/models/" + asset_id)
        if d.get("uid") != asset_id:
            raise SafeError("asset_identity_mismatch")
        return self.normalize(asset_id, d)
