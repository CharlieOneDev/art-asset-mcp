# v0.1.0 implementation security audit

Date: 2026-11-29 JST. This is an implementation review with automated tests, not an
independent penetration test or assurance of a publicly deployed system.

## Enforced and checked

| Boundary | Implementation / evidence |
|---|---|
| Read-only tools | Exactly four tools; no resource/file/exec/upload/import/download tools; Inspector tool enumeration passed |
| Upstream methods | Single GET-only network entry point; adapters use it exclusively |
| SSRF | Exact HTTPS host/path allowlists, no user URL argument, restricted IDs, no userinfo/alternate ports/fragments |
| DNS rebinding | At connection time all DNS answers must be globally routable; connect to validated numeric IP, retain original TLS hostname; rebinding and pinning mock tests passed |
| Redirects/proxies | Redirect following disabled; environment proxy trust disabled; 302 rejected |
| Credentials | Optional Sketchfab server env only, attached solely to api.sketchfab.com; no credential persistence, generic failures, result token redaction; tests verify CDN receives no auth |
| Asset binaries | Poly Haven file-list JSON only; dl.polyhaven.org and Sketchfab download routes are unreachable; no binary download URL in output |
| Images | Official asset-bound Poly Haven preview URLs; 4 MiB input, 8M pixels, single frame, 768px edge, 512 KiB JPEG output; verify types/re-encode; malformed image and wrong asset-ID tests passed |
| Response bounds | Upstream metadata max 16 MiB; returned metadata max 512 KiB (plus images); image input max 4 MiB; compressed responses rejected; chunked byte counting |
| Rate/time | 4 outbound requests concurrently, 250ms global request spacing, 20s total request deadline; 4 active tools and 60 tool calls/minute/process; 90s tool deadline |
| Input/output bounds | Query 300 chars, lists/IDs constrained, 10 comparison refs, 20 results/page, 3 images; textual provider fields truncated |
| Untrusted content | Provider data stays JSON/TextContent; no eval/shell/HTML rendering; explicit untrusted notice; adversarial description test passed |
| Local HTTP | Loopback default, MCP Host/Origin checks, 32 KiB request body; observed bad Host 421, bad Origin 403, oversized body 413, health 200 |
| Privacy | No telemetry or search persistence; cache is public catalog only; access logs disabled; explicit test artifacts gitignored |
| Deployment files | Non-root uid 10001, read-only root, drop all capabilities, no-new-privileges and loopback port in Compose; runtime not tested |

## Remaining risks / limitations

- Prompt injection is **not solved** by labeling data. AI clients must maintain instruction
  boundaries, including OCR/visual content. Lexical matching does not determine intent or
  artistic quality, and API metadata may itself be inaccurate.
- No built-in OAuth or authenticated HTTP multi-tenancy. Before remote deployment, add a
  compatible HTTPS/auth gateway, per-user rate limits, total connection limits, request
  timeouts and network egress policy. Process-local limits are not a distributed quota.
- The DNS-pinning adapter uses httpx/httpcore internal backend plumbing. httpcore is pinned
  to 1.0.9; the lock pins httpx. Updates require regression tests, including TLS hostname
  verification in the deployment environment. DNS resolution may use OS resolver threads;
  call deadlines bound waiting, not the lifetime of an OS DNS syscall.
- Pillow decoding is in process and bounded by bytes/pixels, not a separate seccomp-isolated
  worker. Keep Pillow patched. The container memory/CPU cap is defense in depth and still
  needs runtime verification. A dependency vulnerability could bypass application checks.
- PyPI/dependency vulnerability scanning and an independent security audit were not run.
  Build images/actions use version tags, not immutable image/action digests; pin and verify
  digests as part of release hardening if supply-chain policy requires it.
- Sketchfab authenticated API traffic and current preview redistribution terms remain
  unverified; only links are returned. Do not enable image forwarding before terms review.
- Only macOS was executed locally. Linux, Windows, Docker and public ingress hardening
  are Untested. No public endpoint exists.

## Scope isolation

No existing game code/assets, Blender MCP installation, PlayCanvas MCP installation or
tunnel configuration was changed. Existing Blender's read-only status query succeeded.
The current PlayCanvas MCP instance reported standby because another instance owns its
port; no takeover was attempted. This is an unresolved pre-existing connection status,
not proof of either failure or regression caused by this project. Private scene details
are intentionally not included in this repository.
