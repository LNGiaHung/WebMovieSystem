@echo off
REM Script để start service trên Windows

echo Starting Aspect Extraction Service...

REM Kiểm tra model file
if not exist "full_model_pipeline.pt" (
    echo Model file not found. Looking for it...
    if exist "..\full_model_pipeline.pt" (
        echo Found model in parent directory, copying...
        copy ..\full_model_pipeline.pt .
    ) else (
        echo Model file not found. Please ensure full_model_pipeline.pt exists.
        exit /b 1
    )
)

REM Start service
echo Starting service on port %PORT%...
if "%PORT%"=="" set PORT=8000
uvicorn app:app --host 0.0.0.0 --port %PORT%

