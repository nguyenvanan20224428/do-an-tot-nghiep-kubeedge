@echo off
rem Gia lam camera: phat mot video lap di lap lai thanh luong RTSP gui vao edge.
rem   phat-luong.bat 4                      can 4 khung/giay, nhan dang doi tuong, gui toi edge2
rem   phat-luong.bat 3 dang-nguoi           can 3 khung/giay, nhan dang dang nguoi
rem   phat-luong.bat 4 doi-tuong edge1      gui toi edge1
rem Dung phat: bam phim q
setlocal
set "FPS=%~1"
set "MUC_DICH=%~2"
set "EDGE=%~3"
if not defined FPS set "FPS=4"
if not defined MUC_DICH set "MUC_DICH=doi-tuong"
if not defined EDGE set "EDGE=edge2"
set "IP=192.168.74.12"
if /i "%EDGE%"=="edge1" set "IP=192.168.74.11"

where ffmpeg >nul 2>nul
if not errorlevel 1 goto tim
echo May nay chua co ffmpeg. Chay lenh duoi day, xong thi dong va mo lai PowerShell:
echo   winget install -e --id Gyan.FFmpeg
exit /b 1

:tim
rem Lan dau hoi file video, cac lan sau nho duong dan trong video.txt. Muon doi video thi xoa video.txt
set "GHI=%~dp0video.txt"
set "VIDEO="
if exist "%GHI%" set /p VIDEO=<"%GHI%"
if not defined VIDEO if exist "%USERPROFILE%\Downloads\traffic.mp4" set "VIDEO=%USERPROFILE%\Downloads\traffic.mp4"
if not defined VIDEO goto hoi
set "VIDEO=%VIDEO:"=%"
if exist "%VIDEO%" goto phat

:hoi
echo Keo file video tha vao cua so nay roi bam Enter:
set "VIDEO="
set /p VIDEO=
if not defined VIDEO exit /b 1
set "VIDEO=%VIDEO:"=%"
if exist "%VIDEO%" goto phat
echo Khong thay file nay, thu lai.
goto hoi

:phat
>"%GHI%" echo "%VIDEO%"
rem Thu noi vao edge truoc, de bao loi cho ro
powershell -NoProfile -Command "$c=New-Object Net.Sockets.TcpClient; try { if ($c.ConnectAsync('%IP%',8554).Wait(4000)) { exit 0 } } catch { }; exit 1"
if not errorlevel 1 goto gui
echo Khong noi duoc toi %EDGE% %IP% cong 8554. Kiem tra: may %EDGE% da bat chua, va tren cloud 3-cai-edge.sh %EDGE% da bao XONG chua.
exit /b 1

:gui
echo.
echo Phat "%VIDEO%"
echo Toi %EDGE% %IP%, can %FPS% khung/giay, muc dich %MUC_DICH%
echo Theo doi:  http://192.168.74.10:30810   Xem hinh:  http://%IP%:8091
echo Dung phat: bam phim q
echo.
ffmpeg -hide_banner -loglevel warning -stats -re -stream_loop -1 -i "%VIDEO%" -an -vf scale=960:-2 -r 15 -c:v libx264 -preset ultrafast -tune zerolatency -pix_fmt yuv420p -g 15 -b:v 3M -f rtsp -rtsp_transport tcp "rtsp://%IP%:8554/cam1?fps=%FPS%&muc_dich=%MUC_DICH%"
if "%ERRORLEVEL%"=="0" exit /b 0
echo.
echo Luong bi ngat. Neu chua gui duoc lan nao: kiem tra 3-cai-edge.sh da bao XONG va may nay ping duoc %IP%
exit /b 1
