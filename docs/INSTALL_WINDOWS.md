# Windows installation

## Fresh installation

Larger Windows installers belong in GitHub Releases, outside Git history.
The recommended installation is the latest published **VietnameseSubtitleAIDubberPro_Full_Setup_<version>.exe**. For 3.0.2, check Releases for the matching Full Setup asset or obtain it from the project owner. The Update 3.0.2 EXE requires a supported existing installation.
Run it, after closing the app and saving your work if applicable. It includes
the Windows runtime, OCR and local TTS model assets and the offline NMT
runtime from the earlier full package and model update. Additional optional
AI downloads may still be needed. Verify the app opens with the expected version.

If you receive a split 7-Zip archive, put all three .001, .002 and .003 parts
in the same folder and extract the .001 file using 7-Zip. Run the extracted
installer. Compare the individual volume hashes and the extracted EXE hash
with the provided manifest.

## Fallback installation chain

If the full 2.2.25 package is unavailable, the previously built offline
installation chain is:

1. Put VietnameseSubtitleAIDubberPro_Full_Setup_2.2.3.7z.001 and
   VietnameseSubtitleAIDubberPro_Full_Setup_2.2.3.7z.002 together.
2. Extract the first part using 7-Zip and run
   VietnameseSubtitleAIDubberPro_Full_Setup_2.2.3.exe.
3. Close the app; run VietnameseSubtitleAIDubberPro_Update_2.2.6.exe.
4. Close the app; run the cumulative VietnameseSubtitleAIDubberPro_Update_3.0.2.exe.
5. Start the app and verify version 3.0.2.

Only step 4 is required for an existing supported 2.2.6–3.0.1 installation.
The original baseline files and their update together provide the Windows
runtime and models, which are not in the small source ZIP. Obtain the
baseline files from the project owner's original releases or the GitHub
Release where they are published.

## Verify

For a release file, compare its SHA256 value with the release manifest
using PowerShell's Get-FileHash with -Algorithm SHA256. Before broad
distribution, smoke-test Windows launch, OCR, VieNeu/Piper,
MP4 output, and pause/resume.
