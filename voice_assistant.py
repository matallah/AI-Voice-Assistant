import speech_recognition as sr
import pyttsx3
import requests
import json
import threading
import time
import queue
import numpy as np
import sounddevice as sd
from typing import Optional
import logging
import platform
import subprocess
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VoiceAssistant:
    def __init__(self, lm_studio_url: str = "http://127.0.0.1:1234"):
        self.lm_studio_url = lm_studio_url
        self.recognizer = sr.Recognizer()
        # Voice preferences (can be overridden via env vars)
        self.preferred_voice = os.getenv("VOICE_NAME", "Samantha")
        self.speech_rate = int(os.getenv("VOICE_RATE", "150"))

        # Resolve macOS voice name (best-effort) for the 'say' fallback
        self.macos_voice_name = None
        if platform.system().lower() == 'darwin':
            self.macos_voice_name = self._resolve_macos_voice(self.preferred_voice)

        # Initialize text-to-speech engine (graceful fallback on macOS issues)
        try:
            self.engine = pyttsx3.init()
        except Exception as e:
            self.engine = None
            logger.warning(f"pyttsx3 initialization failed; TTS disabled. Error: {e}")
        self.is_listening = False
        self.audio_queue = queue.Queue()
        
        # Configure speech recognition
        self.recognizer.energy_threshold = 4000
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
        
        # Configure text-to-speech
        if self.engine:
            self.engine.setProperty('rate', self.speech_rate)
            self.engine.setProperty('volume', 0.9)
        
        # Get available voices and set a good one
        if self.engine:
            voices = self.engine.getProperty('voices')
            if voices:
                # Try preferred voice name first
                matched = None
                for voice in voices:
                    if self.preferred_voice.lower() in voice.name.lower():
                        matched = voice
                        break
                # Otherwise prefer a female voice if available
                if not matched:
                    for voice in voices:
                        if "female" in voice.name.lower() or "zira" in voice.name.lower():
                            matched = voice
                            break
                self.engine.setProperty('voice', (matched or voices[0]).id)
        
        logger.info("Voice Assistant initialized successfully")
    
    def speak(self, text: str):
        """Convert text to speech"""
        # Always echo to terminal for visibility
        try:
            print(f"🤖 Assistant: {text}")
        except Exception:
            pass

        if not self.engine:
            # macOS fallback using built-in 'say'
            if platform.system().lower() == 'darwin':
                try:
                    logger.info(f"Speaking (macOS say): {text}")
                    voice_arg = self.macos_voice_name or self.preferred_voice
                    say_cmd = ["say", "-r", str(self.speech_rate)]
                    if voice_arg:
                        say_cmd.extend(["-v", voice_arg])
                    say_cmd.append(text)
                    subprocess.run(say_cmd, check=False)
                    return
                except Exception as e:
                    logger.warning(f"macOS say fallback failed: {e}")
            logger.info(f"(TTS disabled) Assistant: {text}")
            return

    def _resolve_macos_voice(self, preferred_name: str) -> str | None:
        """Return an installed macOS voice name matching the preferred name (best-effort)."""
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
        try:
            logger.info(f"Speaking: {text}")
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            logger.error(f"Error in text-to-speech: {e}")
        
    
    def listen(self) -> Optional[str]:
        """Listen for voice input and convert to text"""
        try:
            with sr.Microphone() as source:
                logger.info("Listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                
            logger.info("Processing speech...")
            text = self.recognizer.recognize_google(audio)
            logger.info(f"Recognized: {text}")
            return text.lower()
            
        except sr.WaitTimeoutError:
            logger.info("No speech detected within timeout")
            return None
        except sr.UnknownValueError:
            logger.info("Could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"Could not request results: {e}")
            return None
        except Exception as e:
            logger.error(f"Error in speech recognition: {e}")
            return None
    
    def send_to_lm_studio(self, message: str) -> Optional[str]:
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
                return None
                
        except requests.exceptions.ConnectionError:
            logger.error("Could not connect to LM Studio. Make sure it's running on http://127.0.0.1:1234")
            return None
        except Exception as e:
            logger.error(f"Error communicating with LM Studio: {e}")
            return None
    
    def process_command(self, text: str) -> str:
        """Process voice commands and generate appropriate responses"""
        if not text:
            return "I didn't catch that. Could you please repeat?"
        
        # Check for wake word or direct commands
        wake_words = ["hey assistant", "hello assistant", "assistant", "hey ai", "hello ai"]
        is_wake_word = any(wake_word in text for wake_word in wake_words)
        
        if is_wake_word:
            # Remove wake word from the actual command
            for wake_word in wake_words:
                text = text.replace(wake_word, "").strip()
            
            if not text:
                return "Hello! I'm your voice assistant. How can I help you today?"
        
        # Send to LM Studio for processing
        response = self.send_to_lm_studio(text)
        
        if response:
            return response
        else:
            return "I'm having trouble connecting to my brain right now. Please check if LM Studio is running."
    
    def run(self):
        """Main loop for voice assistant"""
        self.speak("Voice assistant is ready. Say 'Hey Assistant' to start.")
        
        while True:
            try:
                # Listen for voice input
                text = self.listen()
                
                if text:
                    # Process the command
                    response = self.process_command(text)
                    
                    # Speak the response
                    self.speak(response)
                    
                    # Check for exit command
                    if any(phrase in text for phrase in ["goodbye", "exit", "quit", "stop", "bye"]):
                        self.speak("Goodbye! Have a great day!")
                        break
                
            except KeyboardInterrupt:
                logger.info("Voice assistant stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                time.sleep(1)

def main():
    """Main function to run the voice assistant"""
    print("🎤 Offline Voice Assistant")
    print("=" * 40)
    print("Make sure LM Studio is running on http://127.0.0.1:1234")
    print("Say 'Hey Assistant' to start a conversation")
    print("Say 'Goodbye' to exit")
    print("=" * 40)
    
    assistant = VoiceAssistant()
    assistant.run()

if __name__ == "__main__":
    main()
