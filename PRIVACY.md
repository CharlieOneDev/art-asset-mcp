# Privacy

No telemetry, analytics, tracking SDK, model calls, user accounts or search-history storage
is implemented. Server access logs are disabled. API credentials stay in the server
process environment and are sent only to the matching official API host. Exception bodies
and credentials are not returned to callers; token strings are redacted from result JSON.

Searches for Sketchfab send expanded search terms and filters to Sketchfab. Poly Haven
searches use its public asset catalog; details and preview requests disclose selected IDs
to Poly Haven. Providers see ordinary network information and our identifying User-Agent;
their own policies apply. No full conversations or local game/project files are requested.

A five-minute in-memory cache stores public Poly Haven catalog metadata, not queries.
In-memory rate limiting retains timestamps only. Process shutdown clears these values.
Explicit test scripts save local evidence to gitignored `artifacts/`; delete those files
when no longer needed. MCP clients, reverse proxies and optional tunnel software have
separate privacy/logging behavior; configure those independently.
