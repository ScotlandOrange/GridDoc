@ECHO OFF
CHCP 65001 > NUL
SETLOCAL

PUSHD %~dp0

SET "BUILD_ROOT=%~1"
IF "%BUILD_ROOT%"=="" SET "BUILD_ROOT=_build"
SET "HTML_OUTPUT=%BUILD_ROOT%\html"

REM ============================================================
REM  build.bat - 一键构建 ZFGrid 文档
REM    1. 检查 requirements.txt 中的依赖是否齐全
REM    2. 缺失则调用 install-deps.bat 离线安装
REM    3. 调用 sphinx-build 构建 HTML
REM
REM  用法:
REM    build.bat              -> 输出到 _build\html
REM    build.bat out_dir      -> 输出到 out_dir\html
REM ============================================================

REM ---- 1. 离线安装依赖 (pip 会自动跳过已安装的包) ----
ECHO [1/2] 安装依赖...
python -m pip install --quiet --no-index --find-links deps\wheels -r requirements.txt
IF %ERRORLEVEL% NEQ 0 (
    ECHO [ERROR] 依赖安装失败，构建终止
    POPD
    EXIT /B 1
)
ECHO     依赖就绪

REM ---- 2. Sphinx 构建 ----
ECHO.
ECHO [2/2] 构建 Sphinx 文档到 %HTML_OUTPUT% ...
sphinx-build -b html . "%HTML_OUTPUT%"
IF %ERRORLEVEL% NEQ 0 (
    ECHO [ERROR] Sphinx 构建失败
    POPD
    EXIT /B 1
)

ECHO.
ECHO ============================================================
ECHO  构建完成！输出目录: %HTML_OUTPUT%
ECHO  打开首页:    %HTML_OUTPUT%\index.html
ECHO ============================================================
POPD
ENDLOCAL
