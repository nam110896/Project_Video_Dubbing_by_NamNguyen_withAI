# Video Dubber release workflow

- Ordinary feature changes: update source, regression tests and the small cumulative Windows updater. Preserve the current project and voice checkpoints.
- Build a new standalone Full Setup only when Nam explicitly asks to push/publish a release. Keep previous installers and their checksums. Never send runtime/model binaries into regular Git history.
- Publish the standalone EXE as the primary download in GitHub Releases. Keep the small updater as an optional asset for existing installations. Do not claim an asset is available until the actual release upload is verified.
- For code-only changes, reuse a checksum-verified earlier standalone Full Setup with `packaging/assemble_from_full.py`. If the runtime or models change, rebuild or update the base instead. Verify the resulting payload and smoke-test on Windows before broad distribution.
