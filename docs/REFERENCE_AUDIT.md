# API, reference and naming audit

Checked 2026-11-29 JST (2026-11-28 UTC). Observations are not perpetual guarantees.

## Fixed reference

`ahujasid/mcp-for-blender` HEAD resolved through the GitHub API to
`61054367896ada03694f71591fdbacedb05a5e76`. Its LICENSE says MIT, Copyright (c) 2025
Siddharth Ahuja. Only the license, addon.py and src/blender_mcp/server.py were fetched
for review, not a complete install/clone. The necessary search/preview functions were
read. Implementation here is independent, with no copied executable source.
[Fixed source](https://github.com/ahujasid/mcp-for-blender/tree/61054367896ada03694f71591fdbacedb05a5e76).

## Poly Haven

[API page](https://polyhaven.com/our-api),
[API terms](https://github.com/Poly-Haven/Public-API/blob/master/ToS.md), and
[asset license](https://polyhaven.com/license) were reviewed. The API is currently free
including commercial use, requires identifying User-Agent/Referer and clear attribution.
Asset CC0 is separate from live API service conditions. This implementation includes
Powered by Poly Haven in results and an identifying User-Agent. It only requests
catalog/metadata and the official `cdn.polyhaven.com/asset_img/thumbs/` image returned
by the catalog. `/files` JSON is inspected without following or exposing download URLs.
No API server source is incorporated (that upstream server's AGPL is not the asset license).

## Sketchfab

[Data API](https://sketchfab.com/developers/data-api/v3) documentation search and the
[official Swagger JSON](https://docs.sketchfab.com/data-api/v3/swagger.json) establish
Token and OAuth authentication patterns and that some endpoints are public. The adapter
uses server-only `Authorization: Token ...`. It never calls the Download API, private-model
password endpoints, uploads or OAuth token endpoints. Missing credentials affect only this source.

Direct access to the [API agreement](https://sketchfab.com/developers/terms) and
[developer guidelines](https://sketchfab.com/developers/guidelines) returned HTTP 403
through the documentation retrieval path. Consequently full current terms and thumbnail
redistribution permission have **not** been verified. Thumbnail forwarding is disabled:
only official `media.sketchfab.com` links from model metadata are returned. Review these
terms manually before enabling image redistribution or operating a public service.
Authenticated API behavior also remains Untested without an owner-provided credential.

## Name checks

`https://pypi.org/pypi/art-asset-mcp/json`: HTTP 404.
GitHub repository name search `art-asset-mcp in:name`: total_count 0, incomplete_results false.
No package/name reservation or legal trademark clearance is claimed. Repeat before release.
