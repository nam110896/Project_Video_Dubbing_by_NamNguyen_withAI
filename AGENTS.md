# Start every update here

Read docs/UPDATE_PROMPT.md and follow docs/UPDATE_PLAN.md before planning any change. Users only need to describe the new request. Keep docs/AUDIT_PROMPT.txt as the historical audit record. Run scripts/check_preservation.py against the base SHA and scripts/check_features.py before delivery. Use .github/pull_request_template.md.

# Video Dubber release workflow

- Ordinary feature changes: update source, regression tests and the small cumulative Windows updater. Preserve the current project and voice checkpoints.
- Build a new standalone Full Setup only when Nam explicitly asks to push/publish a release. Keep previous installers and their checksums. Never send runtime/model binaries into regular Git history.
- Publish the standalone EXE as the primary download in GitHub Releases. Keep the small updater as an optional asset for existing installations. Do not claim an asset is available until the actual release upload is verified.
- For code-only changes, reuse a checksum-verified earlier standalone Full Setup with `packaging/assemble_from_full.py`. If the runtime or models change, rebuild or update the base instead. Verify the resulting payload and smoke-test on Windows before broad distribution.

## Feature preservation protocol

Before changing code, read docs/PROJECT_REQUIREMENTS.md, docs/FEATURE_INVENTORY.md, docs/ARCHITECTURE.md and relevant regression entries. For each request follow these stages.

1. Identify active requirements, superseded decisions, conflicts and measurable acceptance criteria. Treat new requests as additions unless explicitly superseded.
2. Record HEAD, branch and working tree status. Preserve uncommitted files. Trace callers, events, dependencies, data formats, prior commits and compatibility risks. Report affected files and features to keep.
3. Use an isolated branch and minimal compatible edits. Before removing anything, trace every reference, historical use, requirement, authorization, replacement and risk. Never silently remove features, change established behavior or retire active requirements without explicit permission. Document security exceptions. Seek approval for consequential recovery decisions.
4. Add or update tests. Run applicable tests, static checks, packaging and manual checks in docs/TEST_MATRIX.md. Investigate failures. No credentials, private media or model binaries in Git.
5. Update requirements, inventory, test matrix, changelog, architecture and regression report. Keep IDs stable. Record evidence and uncertainty.
6. Report new, modified, preserved and removed features, tests passed, failed and not run, unresolved regressions, limitations and rollback reference. Never claim working features or successful tests without evidence. Use PR review, never force push or rewrite shared history, delete branches without approval or merge unresolved critical regressions.
