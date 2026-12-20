# Publish a release

Target repository: https://github.com/nam110896/Project_Video_Dubbing_by_NamNguyen_withAI

The Git history contains source, documentation and packaging scripts.
Large offline installers must be published in GitHub Releases rather than
committed to history. Build a new Full Setup only for an explicit release/push
request. Keep the small update as an optional download.
Do not commit Windows user data, credentials, input/output movies,
or the extracted runtime.

Connect GitHub with repository-scoped write access. Check the target branch
and remote history before committing or pushing; preserve existing work.
For an existing repository, add the source on an appropriate branch and
merge through an ordinary pull request if the main branch is protected.
Do not force-push the repository.

Upload the versioned full setup, SHA256 manifest and optionally the
small updater/source archive as release assets. GitHub's web interface
under Releases → Draft a new release can attach setup files. Use the tag
matching the app version after the source is committed.

Follow [Release workflow](RELEASES.md) to reuse a verified earlier full
installer for code-only releases. Do not claim a release asset is available
until the published download is verified.
