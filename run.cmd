@echo off
rem Usage:  run load ^| run spike ^| run stress    one Locust process (one CPU core)
rem         run stress 4                         1 master + 4 worker processes (one core each)
rem Windows has no --processes, so the workers are started here, each in its own minimised window.
rem They close by themselves when the run ends.
rem Uses the project's own .venv if it exists, otherwise whatever "locust" is on PATH.
set LOCUST=locust
if exist ".venv\Scripts\locust.exe" set LOCUST=".venv\Scripts\locust.exe"
set FILES=locustfiles/shop_user.py,locustfiles/%1_shape.py

if "%2"=="" (
    %LOCUST% -f %FILES% --headless --only-summary
    goto :eof
)

for /L %%i in (1,1,%2) do start "locust worker %%i" /min %LOCUST% -f %FILES% --worker
%LOCUST% -f %FILES% --master --headless --expect-workers %2 --only-summary
