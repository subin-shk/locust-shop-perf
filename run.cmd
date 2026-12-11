@echo off
rem Usage: run spike   or   run stress
"D:\locust1125\.venv\Scripts\locust.exe" -f locustfiles/shop_user.py,locustfiles/%1_shape.py --headless --only-summary
