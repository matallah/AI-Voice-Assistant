# Offline Voice Assistant - PowerShell Installation Script
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "    Offline Voice Assistant Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
    } else {
        throw "Python not found"
    }
} catch {
    Write-Host "❌ Python not found or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python from https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "Make sure to check 'Add Python to PATH' during installation" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if pip is available
Write-Host "Checking pip installation..." -ForegroundColor Yellow
try {
    $pipVersion = pip --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ pip found: $pipVersion" -ForegroundColor Green
    } else {
        throw "pip not found"
    }
} catch {
    Write-Host "❌ pip not found" -ForegroundColor Red
    Write-Host "Please install pip or reinstall Python" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
Write-Host ""

# Install pipwin first (helps with PyAudio on Windows)
Write-Host "1. Installing pipwin..." -ForegroundColor Cyan
try {
    pip install pipwin
    Write-Host "✅ pipwin installed successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to install pipwin" -ForegroundColor Red
    Write-Host "Trying alternative method..." -ForegroundColor Yellow
    pip install --user pipwin
}

# Install PyAudio using pipwin
Write-Host ""
Write-Host "2. Installing PyAudio..." -ForegroundColor Cyan
try {
    pipwin install pyaudio
    Write-Host "✅ PyAudio installed successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to install PyAudio via pipwin" -ForegroundColor Red
    Write-Host "Trying alternative methods..." -ForegroundColor Yellow
    
    # Try conda if available
    try {
        conda install pyaudio -y
        Write-Host "✅ PyAudio installed via conda" -ForegroundColor Green
    } catch {
        Write-Host "❌ Conda not available" -ForegroundColor Red
        Write-Host "Please install PyAudio manually:" -ForegroundColor Yellow
        Write-Host "1. Go to https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio" -ForegroundColor Yellow
        Write-Host "2. Download the appropriate .whl file for your Python version" -ForegroundColor Yellow
        Write-Host "3. Run: pip install [downloaded-file].whl" -ForegroundColor Yellow
    }
}

# Install other dependencies
Write-Host ""
Write-Host "3. Installing other dependencies..." -ForegroundColor Cyan
try {
    pip install -r requirements.txt
    Write-Host "✅ Other dependencies installed successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to install some dependencies" -ForegroundColor Red
    Write-Host "Trying to install them individually..." -ForegroundColor Yellow
    
    $dependencies = @(
        "fastapi==0.104.1",
        "uvicorn==0.24.0",
        "websockets==12.0",
        "requests==2.31.0",
        "speechrecognition==3.10.0",
        "pyttsx3==2.90",
        "numpy==1.24.3",
        "sounddevice==0.4.6",
        "scipy==1.11.4",
        "python-dotenv==1.0.0",
        "pydantic==2.5.0"
    )
    
    foreach ($dep in $dependencies) {
        try {
            pip install $dep
            Write-Host "✅ Installed $dep" -ForegroundColor Green
        } catch {
            Write-Host "❌ Failed to install $dep" -ForegroundColor Red
        }
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "    Installation Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Make sure LM Studio is running on http://127.0.0.1:1234" -ForegroundColor White
Write-Host "2. Test connection: python test_lm_studio.py" -ForegroundColor White
Write-Host "3. Run voice assistant: python simple_voice_assistant.py" -ForegroundColor White
Write-Host ""
Write-Host "If you encounter issues, check setup_guide.md for troubleshooting" -ForegroundColor Yellow
Write-Host ""

Read-Host "Press Enter to continue"
