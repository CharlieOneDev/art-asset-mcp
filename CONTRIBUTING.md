# Contributing

Use Python 3.12 and uv. Run `uv sync --frozen`, pytest, ruff check/format and `uv build`
from the repository root. Mock tests are the default. Live tests require explicit opt-in
and may call only the provider APIs and lawful thumbnails; never real asset downloads.

Keep the four-tool v0.1.0 boundary. Providers implement the same search/details contract.
No Blender, filesystem, execution, generation, import, telemetry or purchase features.
New providers are out of scope for this release. Add evidence for each normalized field,
return null for unknowns and test unknown filtering. Treat remote metadata as untrusted.

Never include game code/assets, secrets, test output, caches or virtual environments.
Preserve license notices. Update both README languages and client/test reports whenever
behavior changes. CI tests three OS families but does not publish anything.

All releases, public repository creation, pushes, PyPI uploads and public plugin submissions
require explicit project-owner authorization. Do not add automated publishing workflows.
