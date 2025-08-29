@echo off
set PROJ=C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub
set PY=C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub\.venv-agent311\Scripts\python.exe

"%PY%" "%PROJ%\perf\compute_equity.py" || exit /b 1
"%PY%" "%PROJ%\perf\plot_equity.py"
"%PY%" "%PROJ%\perf\variant_breakdown.py"
exit /b 0
