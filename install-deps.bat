@ECHO OFF
CHCP 936 > NUL
SETLOCAL

PUSHD %~dp0

SET WHEELS_DIR=deps\wheels
SET ZIP_FILE=deps\zfgrid-deps.zip

REM 如果 wheels 目录不存在但 zip 存在，先解压
IF NOT EXIST "%WHEELS_DIR%\" (
    IF NOT EXIST "%ZIP_FILE%" (
        ECHO [ERROR] 未找到 %WHEELS_DIR%\ 目录或 %ZIP_FILE%，请先将依赖包复制到本目录
        PAUSE
        POPD
        EXIT /B 1
    )
    ECHO [1/2] 解压 %ZIP_FILE% 到 %WHEELS_DIR%\...
    powershell -Command "Expand-Archive -Force -Path '%ZIP_FILE%' -DestinationPath '%WHEELS_DIR%'"
    IF %ERRORLEVEL% NEQ 0 (
        ECHO [ERROR] 解压失败
        PAUSE
        POPD
        EXIT /B 1
    )
) ELSE (
    ECHO [1/2] 检测到 %WHEELS_DIR%\，跳过解压
)

ECHO [2/2] 离线安装依赖...
python -m pip install --no-index --find-links %WHEELS_DIR% -r requirements.txt
IF %ERRORLEVEL% NEQ 0 (
    ECHO [ERROR] 安装失败，请确认 Python 版本与下载时一致
    PAUSE
    POPD
    EXIT /B 1
)

ECHO.
ECHO 安装完成！
ECHO.
PAUSE
POPD
