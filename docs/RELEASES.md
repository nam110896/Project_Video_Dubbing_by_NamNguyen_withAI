# Publishing Full Setup

**For maintainers only.** New users download one standalone EXE in GitHub
Releases. The small Update EXE is optional and needs an installed base.

## Release policy

Build small updates during development and reserve Full Setup for an explicit
release/push request. Do not add the large EXE to normal Git history.
Publish Full Setup and its SHA256 manifest as release assets.

### One-time seed

The verified 2.2.25 Full Setup has SHA256
`b03b7c1b227009534e50e6edd2cde1987bc39cab3d19a5d2c0ac8c773bf27a5e`.
It was built but not yet uploaded to GitHub Releases. Extract the three
provided 7-Zip volumes to obtain the EXE if needed. A maintainer with GitHub
access can create a release and attach the standalone EXE plus the checksum
manifest. Confirm the download before removing the README availability note.

### Future code-only releases

Given the previous verified full installer, Python 3.12, 7-Zip CLI and NSIS
on the build computer, assemble the new full installer from the current source:

```powershell
py -3.12 packaging/assemble_from_full.py "C:\Installer\VietnameseSubtitleAIDubberPro_Full_Setup_2.2.25.exe" --base-sha256 b03b7c1b227009534e50e6edd2cde1987bc39cab3d19a5d2c0ac8c773bf27a5e
```

The script verifies the previous installer, overlays current source, checks the
model hashes, compiles an installer and extracts it for payload verification.
The resulting EXE and checksum appear in `dist/`. Use `--check-only` to
validate the base without building anything. For runtime/model changes a new
verified runtime base is required. The 2.2.27 NSIS template supports this script;
old templates do not. The new assembly path has a verified base preflight,
but its full build is deferred until the next explicit release request.

Publish `VietnameseSubtitleAIDubberPro_Full_Setup_<version>.exe` in Releases,
alongside its checksum; optionally attach the matching Update EXE. Smoke-test
the installer on Windows 10/11, then point README to the published release.
