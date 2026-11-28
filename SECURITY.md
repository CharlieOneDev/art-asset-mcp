# Security policy

v0.1.0 exposes exactly four read-only discovery tools. No execution, filesystem, project
reading, upload, import, purchase, asset download or scene editing tool exists.

Use a private report to the project owner until a verified security contact is published.
Do not post API tokens, personal search content or sensitive logs in public issues.
There is no hosted vulnerability intake endpoint yet.

Network operations are GET-only with fixed API routes and an exact preview CDN/path
allowlist. DNS addresses are validated and pinned when connecting; TLS verifies the
original hostname. Redirects, proxies from the environment, private/local IPs, unexpected
content types and compressed responses are rejected. Requests, decoded images and output
images are bounded. See [the audit](docs/SECURITY_AUDIT.md) for tested defenses and gaps.

Provider descriptions and images remain untrusted data. The server cannot guarantee that
an AI client will resist prompt injection; clients must not execute embedded instructions.
Do not conflate a read-only tool annotation with a security boundary.

HTTP defaults to loopback. Use a dedicated HTTPS/auth gateway for any remote deployment;
never publish a personal workstation listener. Keep dependencies patched and repeat the
DNS pinning/TLS regression tests when updating httpx/httpcore. No automatic release runs.
