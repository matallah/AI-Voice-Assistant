import speech_recognition as sr
import pyttsx3
import requests
import time
import platform
import subprocess
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SimpleVoiceAssistant:
    def __init__(self, lm_studio_url: str = "http://127.0.0.1:1234"):
        self.lm_studio_url = lm_studio_url
        self.recognizer = sr.Recognizer()
        # Initialize text-to-speech engine (graceful fallback on macOS issues)
        try:
            self.engine = pyttsx3.init()
        except Exception as e:
            self.engine = None
            logger.warning(f"pyttsx3 initialization failed; TTS disabled. Error: {e}")
        
        # Configure speech recognition
        self.recognizer.energy_threshold = 3000
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
        
        # Voice preferences (can be overridden via env vars)
        self.preferred_voice = os.getenv("VOICE_NAME", "Samantha")
        self.speech_rate = int(os.getenv("VOICE_RATE", "150"))
        self.macos_voice_name = None
        if platform.system().lower() == 'darwin':
            self.macos_voice_name = self._resolve_macos_voice(self.preferred_voice)

        # Configure text-to-speech
        if self.engine:
            self.engine.setProperty('rate', self.speech_rate)
            self.engine.setProperty('volume', 0.9)
        
        # Set voice
        if self.engine:
            voices = self.engine.getProperty('voices')
            if voices:
                # Try to select preferred voice by name
                match = None
                for v in voices:
                    if self.preferred_voice.lower() in v.name.lower():
                        match = v
                        break
                self.engine.setProperty('voice', (match or voices[0]).id)
        
        logger.info("Simple Voice Assistant initialized")
    
    def speak(self, text: str):
        """Convert text to speech"""
        if not self.engine:
            # macOS fallback using built-in 'say'
            if platform.system().lower() == 'darwin':
                try:
                    voice_arg = self.macos_voice_name or self.preferred_voice
                    say_cmd = ["say", "-r", str(self.speech_rate)]
                    if voice_arg:
                        say_cmd.extend(["-v", voice_arg])
                    say_cmd.append(text)
                    subprocess.run(say_cmd, check=False)
                    return
                except Exception as e:
                    logger.warning(f"macOS say fallback failed: {e}")
            print(f"🤖 Assistant (TTS disabled): {text}")
            return
        try:
            print(f"🤖 Assistant: {text}")
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            logger.error(f"Error in text-to-speech: {e}")
            print(f"🤖 Assistant: {text}")
    
    def listen(self) -> str:
        """Listen for voice input and convert to text"""
        try:
            with sr.Microphone() as source:
                print("🎤 Listening... (speak now)")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                
            print("🔄 Processing speech...")
            text = self.recognizer.recognize_google(audio)
            print(f"👤 You said: {text}")
            return text.lower()
            
        except sr.WaitTimeoutError:
            print("⏰ No speech detected within timeout")
            return ""
        except sr.UnknownValueError:
            print("❓ Could not understand audio")
            return ""
        except sr.RequestError as e:
            logger.error(f"Could not request results: {e}")
            print("❌ Speech recognition service error")
            return ""
        except Exception as e:
            logger.error(f"Error in speech recognition: {e}")
            print("❌ Error in speech recognition")
            return ""
    
    def send_to_lm_studio(self, message: str) -> str:
        """Send message to LM Studio and get response"""
        try:
            payload = {
                "messages": [
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 500,
                "stream": False
            }
            
            print("🧠 Sending to LM Studio...")
            response = requests.post(
                f"{self.lm_studio_url}/v1/chat/completions",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                logger.error(f"LM Studio API error: {response.status_code} - {response.text}")
                return "I'm having trouble connecting to my brain right now."
                
        except requests.exceptions.ConnectionError:
            logger.error("Could not connect to LM Studio")
            return "I can't connect to LM Studio. Please make sure it's running on http://127.0.0.1:1234"
        except Exception as e:
            logger.error(f"Error communicating with LM Studio: {e}")
            return "Sorry, I encountered an error while processing your request."
    
    def run(self):
        """Main loop for voice assistant"""
        print("🎤 Simple Voice Assistant")
        print("=" * 50)
        print("Make sure LM Studio is running on http://127.0.0.1:1234")
        print("Say 'Hey Assistant' to start a conversation")
        print("Say 'Goodbye' to exit")
        print("=" * 50)
        
        self.speak("Hello! I'm your voice assistant. Say 'Hey Assistant' to start.")
        
        while True:
            try:
                # Listen for voice input
                text = self.listen()
                
                if text:
                    # Check for wake word
                    wake_words = ["hey assistant", "hello assistant", "assistant", "hey ai", "hello ai"]
                    is_wake_word = any(wake_word in text for wake_word in wake_words)
                    
                    if is_wake_word:
                        # Remove wake word from the actual command
                        for wake_word in wake_words:
                            text = text.replace(wake_word, "").strip()
                        
                        if not text:
                            self.speak("Hello! How can I help you today?")
                            continue
                    
                    # Check for exit command
                    if any(phrase in text for phrase in ["goodbye", "exit", "quit", "stop", "bye"]):
                        self.speak("Goodbye! Have a great day!")
                        break
                    
                    # Send to LM Studio for processing
                    response = self.send_to_lm_studio(text)
                    self.speak(response)
                
            except KeyboardInterrupt:
                print("\n👋 Voice assistant stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                print("❌ An error occurred. Please try again.")
                time.sleep(1)

    def _resolve_macos_voice(self, preferred_name: str) -> str | None:
        try:
            out = subprocess.check_output(["say", "-v", "?"], text=True)
            lines = [l.strip() for l in out.splitlines() if l.strip()]
            names = []
            for l in lines:
                parts = l.split()
                if parts:
                    names.append(parts[0])
            pref = (preferred_name or "").lower()
            for n in names:
                if n.lower() == pref:
                    return n
            for n in names:
                if pref and pref in n.lower():
                    return n
            female_candidates = [
                "Samantha", "Victoria", "Ava", "Allison", "Serena", "Tessa", "Karen",
                "Moira", "Fiona", "Zosia"
            ]
            for cand in female_candidates:
                for n in names:
                    if n.lower() == cand.lower():
                        return n
            return None
        except Exception as e:
            logger.debug(f"Unable to list macOS voices: {e}")
            return None

def main():
    """Main function to run the simple voice assistant"""
    assistant = SimpleVoiceAssistant()
    assistant.run()

if __name__ == "__main__":
    main()
