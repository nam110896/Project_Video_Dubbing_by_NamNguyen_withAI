# Publish a release

Target repository: https://github.com/nam110896/Project_Video_Dubbing_by_NamNguyen_withAI

The Git history should contain the source, documentation, packaging scripts,
the small 2.2.25 updater and the original source archive. Large offline
installers should be attached to a GitHub Release for version v2.2.25.
Do not commit any Windows user data, credentials, input/output movies,
or the extracted runtime.

Connect GitHub with repository-scoped write access. Check the target branch
and remote history before committing or pushing; preserve existing work.
For an existing repository, add the source on an appropriate branch and
merge through an ordinary pull request if the main branch is protected.
Do not force-push the repository.

Upload the versioned full setup or the documented baseline installer set
as release assets, together with the latest small updater, source ZIP
and SHA256 manifest. GitHub's web interface under Releases → Draft a new
release can attach the setup files. Use v2.2.25 as the release tag after
the source is committed.

If assembling the complete setup again, place the original 2.2.3 split
archive and 2.2.6 update in one folder, install 7-Zip and NSIS build
tools, and run:

~~~powershell
py -3.12 packaging/assemble_full.py "D:\VideoDubberBaseline" --seven "C:\Program Files\7-Zip\7z.exe"
~~~

The script checks the exact baseline asset hashes and writes a new installer
using the same 2.2.25 source and model files. It requires sufficient free
disk space and does not touch a user's installed app or personal data.
