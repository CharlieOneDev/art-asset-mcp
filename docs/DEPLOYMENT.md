# Deployment and manual release

## Local and container

Use `uv sync --frozen --python 3.12`, then stdio or HTTP as shown in the README.
A prepared container configuration is available with `docker compose up --build`.
It runs as uid/gid 10001 with a read-only filesystem, dropped capabilities and
`no-new-privileges`; no writable cache volume is needed. Published port 8765 is loopback.
Docker was unavailable in the development environment, so build/runtime/health/container
filesystem behavior remains Untested. Test before relying on deployment hardening.

## Dedicated public service (owner-operated)

Provision an independent server under an owned HTTPS hostname. Do not expose a personal
computer or reuse a game/Blender service. Put an OAuth-capable authenticated gateway in
front of `/mcp`, restrict backend ingress to that gateway, configure exact allowed hosts,
limit body size to 32 KiB, add per-client request/connection limits and redact logs.
The Python server does not implement OAuth or tenant identity. A static token gateway
may suit Codex but is not a tested universal substitute for remote connector OAuth.

Allow outbound HTTPS only to `api.polyhaven.com`, `api.sketchfab.com` and
`cdn.polyhaven.com`, using a DNS-aware egress policy. Do not allow binary asset hosts.
Keep the non-root/read-only container restrictions. Re-run unit, real-provider, protocol,
Inspector and client-vision tests on the actual host. Rotate credentials via secret storage.
No service was purchased or deployed during development.

## Owner-only open-source release checklist

1. Review unresolved provider terms and Sketchfab live behavior. Complete Linux, Windows,
   container and target platform tests; update reports without inventing passes.
2. Recheck the PyPI normalized name and repository/name availability. The 2026-11-29 JST
   checks found PyPI `art-asset-mcp` HTTP 404 and GitHub name search total_count 0; these are
   point-in-time observations, not reservation or trademark clearance.
3. Review `git ls-files` and secret scans; exclude virtual environments, artifacts, local
   paths, any unrelated code/assets and credentials. Confirm MIT scope and dependency notices.
4. Build from `uv.lock`, inspect wheel/sdist contents and install them into a clean environment.
5. The owner may manually create the intended repository, configure a remote, review the
   staged tree and push. No remote, push, tag or public service is created automatically.
6. Only the owner may manually publish PyPI packages, GitHub Releases or submit a public
   plugin. Secure MCP Tunnel is for private tests, not public plugin distribution.

Cross-platform CI runs on repository pushes. Consult the GitHub Actions run for the current commit; local validation alone does not establish a cross-platform pass.
