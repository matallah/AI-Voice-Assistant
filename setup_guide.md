# 🚀 Complete Setup Guide for Offline Voice Assistant

## Prerequisites Installation

### 1. Install Python

**Option A: Download from python.org (Recommended)**
1. Go to https://www.python.org/downloads/
2. Download Python 3.8 or higher for Windows
3. **IMPORTANT**: Check "Add Python to PATH" during installation
4. Complete the installation

**Option B: Install from Microsoft Store**
1. Open Microsoft Store
2. Search for "Python 3.11" or latest version
3. Click Install

**Verify Installation:**
```bash
python --version
# or
py --version
```

### 2. Install LM Studio

1. Go to https://lmstudio.ai/
2. Download and install LM Studio
3. Open LM Studio
4. Download a model (e.g., Llama 2, Mistral, etc.)
5. Load the model
6. Click "Start Server" (should run on port 1234)

## Voice Assistant Setup

### Step 1: Install Dependencies

**Option A: Using the batch file (Windows)**
```bash
# Double-click install_dependencies.bat
# OR run in PowerShell:
.\install_dependencies.bat
```

**Option B: Manual installation**
```bash
# Install pipwin (helps with PyAudio on Windows)
pip install pipwin

# Install PyAudio
pipwin install pyaudio

# Install other dependencies
pip install -r requirements.txt
```

**Option C: If PyAudio fails, try these alternatives:**
```bash
# Method 1: Use conda
conda install pyaudio

# Method 2: Download wheel file
# Go to https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
# Download appropriate .whl file for your Python version
pip install PyAudio-0.2.11-cp39-cp39-win_amd64.whl
```

### Step 2: Test LM Studio Connection

```bash
python test_lm_studio.py
```

This will verify that:
- LM Studio is running
- The server is accessible
- A model is loaded and responding

### Step 3: Run the Voice Assistant

**For beginners (recommended):**
```bash
python simple_voice_assistant.py
```

**For advanced users:**
```bash
python voice_assistant.py
```

**For web interface:**
```bash
python web_interface.py
# Then open http://localhost:8000 in your browser
```

## Troubleshooting

### Python Not Found
- Make sure Python is installed and added to PATH
- Try using `py` instead of `python`
- Restart your terminal after installation

### PyAudio Installation Issues
```bash
# Method 1: Use pipwin
pip install pipwin
pipwin install pyaudio

# Method 2: Install Visual C++ Build Tools
# Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Method 3: Use conda
conda install pyaudio
```

### Microphone Issues
1. Check Windows microphone permissions
2. Make sure no other app is using the microphone
3. Test microphone in Windows Settings
4. Try a different microphone

### LM Studio Connection Issues
1. Make sure LM Studio is running
2. Check that server is started on port 1234
3. Verify a model is loaded
4. Check firewall settings

### Speech Recognition Issues
- Speak clearly and slowly
- Reduce background noise
- Adjust microphone sensitivity in the code
- Check internet connection (needed for Google Speech Recognition)

## Quick Start Checklist

- [ ] Python 3.8+ installed
- [ ] LM Studio installed and running
- [ ] Model loaded in LM Studio
- [ ] Server started on port 1234
- [ ] Dependencies installed
- [ ] Connection test passed
- [ ] Microphone working
- [ ] Speakers working

## Usage Tips

1. **Wake Word**: Say "Hey Assistant" to activate
2. **Clear Speech**: Speak clearly and at normal volume
3. **Background Noise**: Minimize background noise for better recognition
4. **Exit**: Say "Goodbye" to stop the assistant
5. **Pause**: Wait for the assistant to finish speaking before talking again

## Advanced Configuration

### Adjust Microphone Sensitivity
Edit `simple_voice_assistant.py`:
```python
self.recognizer.energy_threshold = 3000  # Lower = more sensitive
```

### Change Speech Speed
```python
self.engine.setProperty('rate', 150)  # Words per minute
```

### Change Voice
```python
voices = self.engine.getProperty('voices')
self.engine.setProperty('voice', voices[1].id)  # Use different voice
```

## Support

If you encounter issues:
1. Check the troubleshooting section above
2. Run the connection test: `python test_lm_studio.py`
3. Check the logs for error messages
4. Make sure all prerequisites are installed correctly

---

**Happy voice assisting! 🎤✨**
