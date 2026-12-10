@echo off
chcp 65001 >nul
cd /d "%~dp0"
title US Brief Daily - klip indirici
echo ============================================
echo  Haber klipleri indiriliyor. Pencereyi KAPATMAYIN.
echo  Bitince "haber_klipler.zip" dosyasi bu klasorde olacak.
echo ============================================
set PS=powershell -NoProfile -ExecutionPolicy Bypass -Command "$ProgressPreference='SilentlyContinue'; [Net.ServicePointManager]::SecurityProtocol='Tls12';
if not exist yt-dlp.exe (
  echo [1/4] yt-dlp indiriliyor...
  %PS% Invoke-WebRequest -Uri 'https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe' -OutFile 'yt-dlp.exe'"
)
if not exist ffmpeg.exe (
  echo [2/4] ffmpeg indiriliyor ^(biraz surer^)...
  %PS% Invoke-WebRequest -Uri 'https://github.com/yt-dlp/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip' -OutFile 'ff.zip'; Expand-Archive ff.zip -DestinationPath ff -Force; Copy-Item (Get-ChildItem ff -Recurse -Filter ffmpeg.exe ^| Select-Object -First 1).FullName .; Remove-Item ff.zip; Remove-Item ff -Recurse -Force"
)
mkdir ham 2>nul
mkdir klipler 2>nul
echo [3/4] Videolar indiriliyor...
for %%V in (yKeocCHlOWU HZ2y6Ic2d0k wqdJA85Ojw8 Yhq_5_NRdfE 6d93UkDu9mc Rw4zbzWqX08 c9xvlLTtHyc JWKEd488L8Q IyXxEFqJUpg Habxu7Qra3c O6dheiURBw0 NjA_Gf5c62c kr_6AQwDnkM lBHum_8zj48) do (
  echo   - %%V
  yt-dlp.exe --ffmpeg-location . -f "bv*[height<=720]+ba/b[height<=720]" --merge-output-format mp4 --download-sections "*0-240" --write-auto-subs --write-subs --sub-langs "en.*" --sub-format vtt --no-playlist -o "ham\%%V.%%(ext)s" "https://www.youtube.com/watch?v=%%V"
)
echo [4/4] Kucultuluyor ve paketleniyor...
for %%F in (ham\*.mp4) do ffmpeg.exe -loglevel error -y -i "%%F" -vf scale=-2:720 -c:v libx264 -crf 30 -preset veryfast -c:a aac -b:a 96k "klipler\%%~nF.mp4"
copy ham\*.vtt klipler\ >nul 2>nul
%PS% Compress-Archive -Path 'klipler\*' -DestinationPath 'haber_klipler.zip' -Force"
echo.
echo BITTI! "haber_klipler.zip" dosyasini Claude sohbetine surukleyin.
pause
