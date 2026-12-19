@echo off
rem Starts the port. Copied into run\ by: python scripts/yotei.py game
rem GhostOfYotei.exe carries a Low integrity label, so it reads the dump through app0 but cannot write to it.
setlocal
cd /d "%~dp0"
set APS5_GPU_ENGINE=kyty
set KYTY_GPU_HOST_MODULE=astrohybrid_host.dll
rem Yotei maps fixed pools at 0x1000000000 + table 0x1b95200 (eboot f_1100570) =
rem 0, 0x1000000000, 0x4000000000, 0x6000000000, 0x7000000000, 0x8000000000, 0xec00000000:
rem the whole 0x1000000000-0xec00000000 range belongs to the game; Kyty keeps its own window above.
set KYTY_GPU_FIXED_RANGES=1000000000+DC00000000
rem Yotei CS 0x2b6417d1a9a30084 shares a small tail block between an if and its sibling path;
rem without copying it Kyty runs the shader in the CFG dispatcher (6 s per dispatch, 0.2 fps).
set KYTY_CFG_CLONE_TAILS=1
rem Shaders: build new pipelines in the background (skip only draws that are safe to drop), keep a journal, precompile it on 8 threads at start.
set KYTY_PIPELINE_SKIP=1
set KYTY_PIPELINE_JOURNAL=1
set KYTY_SHADER_PRECOMPILE=1
set KYTY_SHADER_PRECOMPILE_THREADS=8
set APS5_LOG_TIMESTAMPS=1
rem Only our own GCC runtime: Git's ucrt64 libstdc++ on PATH has other exports (error 127).
set "PATH=%~dp0;%SystemRoot%\system32;%SystemRoot%;%SystemRoot%\System32\Wbem"
"%~dp0GhostOfYotei.exe"
