@ECHO OFF
CHCP 936 > NUL
SETLOCAL

PUSHD %~dp0

SET WHEELS_DIR=deps\wheels
SET ZIP_FILE=deps\zfgrid-deps.zip

IF NOT EXIST "deps\" MKDIR deps

ECHO [1/3] 下载依赖到 %WHEELS_DIR%\...
python -m pip download -r requirements.txt -d %WHEELS_DIR%
IF %ERRORLEVEL% NEQ 0 (
    ECHO [ERROR] 下载失败，请检查网络连接和 Python 环境
    PAUSE
    POPD
    EXIT /B 1
)

ECHO [2/3] 安装依赖...
python -m pip install --no-index --find-links %WHEELS_DIR% -r requirements.txt
IF %ERRORLEVEL% NEQ 0 (
    ECHO [ERROR] 安装失败
    PAUSE
    POPD
    EXIT /B 1
)

ECHO [3/3] 打包为 %ZIP_FILE%...
powershell -Command "Compress-Archive -Force -Path '%WHEELS_DIR%\*' -DestinationPath '%ZIP_FILE%'"
IF %ERRORLEVEL% NEQ 0 (
    ECHO [ERROR] 打包失败
    PAUSE
    POPD
    EXIT /B 1
)

ECHO.
ECHO 完成！
ECHO   - 依赖已安装到当前 Python 环境
ECHO   - 离线包已保存至 %ZIP_FILE%
ECHO   - 将 deps\zfgrid-deps.zip、requirements.txt、install-deps.bat 复制到目标机器后运行 install-deps.bat
ECHO.
PAUSE
POPD
