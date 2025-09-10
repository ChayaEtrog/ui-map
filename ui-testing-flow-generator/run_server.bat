@echo off
cd /d "c:\ComputerPrograming\Quinn ui-map\two\ui-testing-flow-generator"
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
pause
