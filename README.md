# 🎤 Offline Voice Assistant

A fully offline voice assistant that connects to your local LM Studio installation for AI processing. This solution provides both a command-line interface and a web-based interface for voice interaction.

## ✨ Features

- **Fully Offline**: No internet required for AI processing
- **Voice Recognition**: Local speech-to-text using Google's speech recognition
- **Text-to-Speech**: Local TTS using pyttsx3
- **LM Studio Integration**: Connects to your local LM Studio API
- **Multiple Interfaces**: Command-line and web-based options
- **Wake Word Support**: Say "Hey Assistant" to activate
- **Real-time Processing**: Instant voice interaction

## 🚀 Quick Start

### Prerequisites

1. **LM Studio**: Make sure LM Studio is installed and running on `http://127.0.0.1:1234`
2. **Python 3.8+**: Required for running the voice assistant
3. **Microphone**: Working microphone for voice input
4. **Speakers**: For audio output

### Installation

1. **Clone or download this project**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Start LM Studio**:
   - Open LM Studio
   - Load your preferred model
   - Start the local server on port 1234

### Usage

#### Option 1: Simple Command-Line Interface (Recommended for beginners)

```bash
python simple_voice_assistant.py
```

This is the easiest way to get started. Just run the script and start talking!

#### Option 2: Full Voice Assistant

```bash
python voice_assistant.py
```

More advanced features with better error handling and logging.

#### Option 3: Web Interface

```bash
python web_interface.py
```

Then open your browser to `http://localhost:8000` for a beautiful web interface.

## 🎯 How to Use

1. **Start the voice assistant** (choose one of the options above)

2. **Wait for the greeting**: The assistant will say "Hello! I'm your voice assistant"

3. **Activate with wake word**: Say "Hey Assistant" followed by your question
   - Example: "Hey Assistant, what's the weather like?"
   - Example: "Hey Assistant, tell me a joke"

4. **Direct commands**: You can also speak directly without the wake word
   - Example: "What time is it?"
   - Example: "How are you?"

5. **Exit**: Say "Goodbye" to stop the assistant

## 🔧 Configuration

### LM Studio Settings

Make sure your LM Studio is configured with:
- **Server URL**: `http://127.0.0.1:1234`
- **API Endpoint**: `/v1/chat/completions`
- **Model**: Any compatible model loaded in LM Studio

### Voice Assistant Settings

You can modify these settings in the code:

```python
# Speech recognition settings
self.recognizer.energy_threshold = 3000  # Adjust microphone sensitivity
self.recognizer.pause_threshold = 0.8    # Pause detection

# Text-to-speech settings
self.engine.setProperty('rate', 150)     # Speech speed
self.engine.setProperty('volume', 0.9)   # Volume level
```

## 🛠️ Troubleshooting

### Common Issues

1. **"Could not connect to LM Studio"**
   - Make sure LM Studio is running
   - Check that the server is on port 1234
   - Verify the model is loaded and running

2. **"Could not understand audio"**
   - Check your microphone permissions
   - Speak more clearly and slowly
   - Reduce background noise
   - Adjust `energy_threshold` in the code

3. **"Error accessing microphone"**
   - Check microphone permissions in your OS
   - Make sure no other app is using the microphone
   - Try a different microphone

4. **Installation Issues**
   - On Windows, you might need to install Visual C++ Build Tools
   - For PyAudio issues: `pip install pipwin` then `pipwin install pyaudio`

### Windows-Specific Setup

If you encounter PyAudio installation issues on Windows:

```bash
# Install pipwin first
pip install pipwin

# Then install PyAudio
pipwin install pyaudio

# Or try the wheel file
pip install PyAudio-0.2.11-cp39-cp39-win_amd64.whl
```

## 📁 Project Structure

```
AI/
├── voice_assistant.py          # Main voice assistant (advanced)
├── simple_voice_assistant.py   # Simple voice assistant (recommended)
├── web_interface.py           # Web-based interface
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

## 🔒 Privacy & Security

- **100% Offline**: All AI processing happens locally on your machine
- **No Data Collection**: No voice data is sent to external servers
- **Local Processing**: Speech recognition and TTS run locally
- **Secure**: No internet connection required for core functionality

## 🎨 Customization

### Adding Custom Commands

You can add custom voice commands by modifying the `process_command` method:

```python
def process_command(self, text: str) -> str:
    # Add custom commands here
    if "open notepad" in text:
        os.system("notepad")
        return "Opening notepad"
    
    # Default LM Studio processing
    return self.send_to_lm_studio(text)
```

### Changing Wake Words

Modify the wake words in the code:

```python
wake_words = ["hey assistant", "hello assistant", "assistant", "hey ai", "hello ai"]
```

### Adjusting Voice Settings

```python
# Change speech rate (words per minute)
self.engine.setProperty('rate', 150)

# Change volume (0.0 to 1.0)
self.engine.setProperty('volume', 0.9)

# Change voice
voices = self.engine.getProperty('voices')
self.engine.setProperty('voice', voices[1].id)  # Use second voice
```

## 🤝 Contributing

Feel free to contribute improvements, bug fixes, or new features!

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **LM Studio**: For providing the local AI processing capability
- **Google Speech Recognition**: For speech-to-text functionality
- **pyttsx3**: For text-to-speech functionality
- **FastAPI**: For the web interface

---

**Enjoy your fully offline voice assistant! 🎤✨**
