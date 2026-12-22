@echo off
setlocal
cd /d "%~dp0"
if not exist samples mkdir samples
for %%F in (a1.png a2.png a3.png) do (
    if not exist "samples\%%F" (
        curl.exe -fSL "https://raw.githubusercontent.com/opencv/opencv_extra/4.x/testdata/stitching/%%F" -o "samples\%%F.part" || goto failed
        ren "samples\%%F.part" "%%F" || goto failed
    )
)
echo Demo ready. Open Start.cmd.
pause
exit /b 0
:failed
echo Download failed. Check your internet connection or use the links in README.md.
pause
exit /b 1
