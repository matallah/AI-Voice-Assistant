from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import json
import asyncio
import logging
from voice_assistant import VoiceAssistant
import threading
import queue
import requests

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Offline Voice Assistant")

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []
        self.voice_assistant = VoiceAssistant()
        self.is_listening = False
        self.audio_queue = queue.Queue()
        self.lm_url = "http://127.0.0.1:1234"

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove broken connections
                self.active_connections.remove(connection)

manager = ConnectionManager()

@app.get("/", response_class=HTMLResponse)
async def get():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Offline Voice Assistant</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 0;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
            }
            .container {
                background: white;
                border-radius: 20px;
                padding: 40px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                max-width: 600px;
                width: 100%;
                text-align: center;
            }
            h1 {
                color: #333;
                margin-bottom: 30px;
                font-size: 2.5em;
            }
            .status {
                padding: 15px;
                border-radius: 10px;
                margin: 20px 0;
                font-weight: bold;
            }
            .status.connected {
                background: #d4edda;
                color: #155724;
                border: 1px solid #c3e6cb;
            }
            .status.disconnected {
                background: #f8d7da;
                color: #721c24;
                border: 1px solid #f5c6cb;
            }
            .controls {
                margin: 30px 0;
            }
            .meter {
                height: 12px;
                background: #e9ecef;
                border-radius: 6px;
                overflow: hidden;
                margin: 10px 0 20px;
            }
            .meter-fill {
                height: 100%;
                width: 0%;
                background: linear-gradient(90deg, #4caf50, #ff9800);
                transition: width 0.05s linear;
            }
            .chat-input {
                display: flex;
                gap: 10px;
                margin-top: 10px;
            }
            .chat-input input {
                flex: 1;
                padding: 10px 14px;
                border: 1px solid #ddd;
                border-radius: 8px;
                font-size: 14px;
            }
            .chat-input button {
                padding: 10px 18px;
            }
            button {
                background: linear-gradient(45deg, #667eea, #764ba2);
                color: white;
                border: none;
                padding: 15px 30px;
                border-radius: 25px;
                font-size: 16px;
                cursor: pointer;
                margin: 10px;
                transition: transform 0.2s;
                box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            }
            button:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(0,0,0,0.3);
            }
            button:disabled {
                background: #ccc;
                cursor: not-allowed;
                transform: none;
            }
            .chat-container {
                background: #f8f9fa;
                border-radius: 15px;
                padding: 20px;
                margin: 20px 0;
                max-height: 400px;
                overflow-y: auto;
                text-align: left;
            }
            .message {
                margin: 10px 0;
                padding: 10px 15px;
                border-radius: 10px;
                max-width: 80%;
            }
            .user-message {
                background: #007bff;
                color: white;
                margin-left: auto;
            }
            .assistant-message {
                background: #e9ecef;
                color: #333;
            }
            .mic-button {
                width: 80px;
                height: 80px;
                border-radius: 50%;
                background: linear-gradient(45deg, #ff6b6b, #ee5a24);
                border: none;
                color: white;
                font-size: 24px;
                cursor: pointer;
                transition: all 0.3s;
                box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            }
            .mic-button:hover {
                transform: scale(1.1);
                box-shadow: 0 6px 20px rgba(0,0,0,0.3);
            }
            .mic-button.listening {
                background: linear-gradient(45deg, #ff4757, #ff3838);
                animation: pulse 1.5s infinite;
            }
            @keyframes pulse {
                0% { transform: scale(1); }
                50% { transform: scale(1.05); }
                100% { transform: scale(1); }
            }
            .instructions {
                background: #e3f2fd;
                border-radius: 10px;
                padding: 20px;
                margin: 20px 0;
                border-left: 4px solid #2196f3;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎤 Offline Voice Assistant</h1>
            
            <div id="status" class="status disconnected">
                Disconnected from server
            </div>
            
            <div class="instructions">
                <h3>How to use:</h3>
                <p>1. Make sure LM Studio is running on http://127.0.0.1:1234</p>
                <p>2. Click the microphone button to start listening</p>
                <p>3. Say "Hey Assistant" followed by your question</p>
                <p>4. Say "Goodbye" to stop the assistant</p>
            </div>
            
            <div class="controls">
                <button id="micButton" class="mic-button" onclick="toggleListening()">
                    🎤
                </button>
                <br>
                <button onclick="clearChat()">Clear Chat</button>
                <button onclick="testConnection()">Test Connection</button>
                <div class="meter"><div id="level" class="meter-fill"></div></div>
                <div class="chat-input">
                    <input id="textInput" type="text" placeholder="Type a message and press Enter" onkeydown="if(event.key==='Enter'){sendText()}" />
                    <button onclick="sendText()">Send</button>
                </div>
            </div>
            
            <div class="chat-container" id="chatContainer">
                <div class="message assistant-message">
                    Welcome! Click the microphone to start talking with your AI assistant.
                </div>
            </div>
        </div>

        <script>
            let ws = null;
            let isListening = false;
            let mediaRecorder = null;
            let audioChunks = [];
            let audioContext = null;
            let analyser = null;
            let meterTimer = null;

            function connect() {
                const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
                const wsUrl = `${protocol}//${window.location.host}/ws`;
                
                ws = new WebSocket(wsUrl);
                
                ws.onopen = function() {
                    document.getElementById('status').className = 'status connected';
                    document.getElementById('status').textContent = 'Connected to server';
                };
                
                ws.onclose = function() {
                    document.getElementById('status').className = 'status disconnected';
                    document.getElementById('status').textContent = 'Disconnected from server';
                    setTimeout(connect, 3000);
                };
                
                ws.onmessage = function(event) {
                    const data = JSON.parse(event.data);
                    handleMessage(data);
                };
            }

            function handleMessage(data) {
                const chatContainer = document.getElementById('chatContainer');
                
                if (data.type === 'user_message') {
                    const userDiv = document.createElement('div');
                    userDiv.className = 'message user-message';
                    userDiv.textContent = data.message;
                    chatContainer.appendChild(userDiv);
                } else if (data.type === 'assistant_message') {
                    const assistantDiv = document.createElement('div');
                    assistantDiv.className = 'message assistant-message';
                    assistantDiv.textContent = data.message;
                    chatContainer.appendChild(assistantDiv);
                } else if (data.type === 'assistant_delta') {
                    let last = chatContainer.lastElementChild;
                    if (!last || !last.classList.contains('assistant-message')) {
                        last = document.createElement('div');
                        last.className = 'message assistant-message';
                        last.textContent = '';
                        chatContainer.appendChild(last);
                    }
                    last.textContent += data.delta;
                } else if (data.type === 'assistant_end') {
                    // no-op; final token already appended
                } else if (data.type === 'status') {
                    document.getElementById('status').textContent = data.message;
                }
                
                chatContainer.scrollTop = chatContainer.scrollHeight;
            }

            async function toggleListening() {
                if (!isListening) {
                    await startListening();
                } else {
                    stopListening();
                }
            }

            async function startListening() {
                try {
                    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                    mediaRecorder = new MediaRecorder(stream);

                    // Create live audio meter
                    audioContext = new (window.AudioContext || window.webkitAudioContext)();
                    const source = audioContext.createMediaStreamSource(stream);
                    analyser = audioContext.createAnalyser();
                    analyser.fftSize = 512;
                    source.connect(analyser);
                    const dataArray = new Uint8Array(analyser.frequencyBinCount);
                    const levelEl = document.getElementById('level');
                    const draw = () => {
                        analyser.getByteTimeDomainData(dataArray);
                        // Compute RMS
                        let sum = 0;
                        for (let i = 0; i < dataArray.length; i++) {
                            const v = (dataArray[i] - 128) / 128;
                            sum += v * v;
                        }
                        const rms = Math.sqrt(sum / dataArray.length);
                        const pct = Math.min(100, Math.max(0, Math.round(rms * 200)));
                        levelEl.style.width = pct + '%';
                        meterTimer = requestAnimationFrame(draw);
                    };
                    meterTimer = requestAnimationFrame(draw);
                    
                    mediaRecorder.ondataavailable = function(event) {
                        audioChunks.push(event.data);
                    };
                    
                    mediaRecorder.onstop = function() {
                        const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
                        sendAudio(audioBlob);
                        audioChunks = [];
                    };
                    
                    mediaRecorder.start();
                    isListening = true;
                    document.getElementById('micButton').classList.add('listening');
                    document.getElementById('micButton').textContent = '🔴';
                    
                    if (ws && ws.readyState === WebSocket.OPEN) {
                        ws.send(JSON.stringify({ type: 'start_listening' }));
                    }
                    
                } catch (error) {
                    console.error('Error accessing microphone:', error);
                    alert('Error accessing microphone. Please check permissions.');
                }
            }

            function stopListening() {
                if (mediaRecorder && isListening) {
                    mediaRecorder.stop();
                    mediaRecorder.stream.getTracks().forEach(track => track.stop());
                    if (meterTimer) cancelAnimationFrame(meterTimer);
                    const levelEl = document.getElementById('level');
                    if (levelEl) levelEl.style.width = '0%';
                    if (audioContext) {
                        audioContext.close();
                        audioContext = null;
                    }
                    isListening = false;
                    document.getElementById('micButton').classList.remove('listening');
                    document.getElementById('micButton').textContent = '🎤';
                    
                    if (ws && ws.readyState === WebSocket.OPEN) {
                        ws.send(JSON.stringify({ type: 'stop_listening' }));
                    }
                }
            }

            function sendAudio(audioBlob) {
                if (ws && ws.readyState === WebSocket.OPEN) {
                    const reader = new FileReader();
                    reader.onload = function() {
                        ws.send(JSON.stringify({
                            type: 'audio_data',
                            data: reader.result
                        }));
                    };
                    reader.readAsDataURL(audioBlob);
                }
            }

            function sendText() {
                const input = document.getElementById('textInput');
                const text = input.value.trim();
                if (!text) return;
                if (ws && ws.readyState === WebSocket.OPEN) {
                    ws.send(JSON.stringify({ type: 'chat', text }));
                    handleMessage({ type: 'user_message', message: text });
                    input.value = '';
                }
            }

            function clearChat() {
                document.getElementById('chatContainer').innerHTML = 
                    '<div class="message assistant-message">Chat cleared. Ready for new conversation.</div>';
            }

            function testConnection() {
                if (ws && ws.readyState === WebSocket.OPEN) {
                    ws.send(JSON.stringify({ type: 'test' }));
                } else {
                    alert('Not connected to server');
                }
            }

            // Connect on page load
            connect();
        </script>
    </body>
    </html>
    """

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "test":
                await manager.send_personal_message(
                    json.dumps({"type": "assistant_message", "message": "Connection test successful!"}),
                    websocket
                )
            elif message.get("type") == "start_listening":
                await manager.send_personal_message(
                    json.dumps({"type": "status", "message": "Listening..."}),
                    websocket
                )
            elif message.get("type") == "stop_listening":
                await manager.send_personal_message(
                    json.dumps({"type": "status", "message": "Stopped listening"}),
                    websocket
                )
            elif message.get("type") == "audio_data":
                # Process audio data (simplified - in real implementation you'd process the audio)
                await manager.send_personal_message(
                    json.dumps({"type": "assistant_message", "message": "Audio received! Processing..."}),
                    websocket
                )
            elif message.get("type") == "chat":
                user_text = message.get("text", "")
                await manager.send_personal_message(
                    json.dumps({"type": "status", "message": "Thinking..."}),
                    websocket
                )

                async def stream_completion():
                    try:
                        payload = {
                            "messages": [
                                {"role": "user", "content": user_text}
                            ],
                            "temperature": 0.7,
                            "max_tokens": 512,
                            "stream": True
                        }
                        full_text = ""
                        with requests.post(
                            f"{manager.lm_url}/v1/chat/completions",
                            json=payload,
                            headers={"Content-Type": "application/json"},
                            stream=True,
                            timeout=300
                        ) as r:
                            r.raise_for_status()
                            for line in r.iter_lines(decode_unicode=True):
                                if not line:
                                    continue
                                if line.startswith("data: "):
                                    data_str = line[len("data: "):].strip()
                                    if data_str == "[DONE]":
                                        await manager.send_personal_message(
                                            json.dumps({"type": "assistant_end"}),
                                            websocket
                                        )
                                        # Print full response on server
                                        try:
                                            logger.info(f"Assistant: {full_text}")
                                        except Exception:
                                            pass
                                        # Speak the full response on the server side (non-blocking)
                                        if full_text.strip():
                                            threading.Thread(
                                                target=manager.voice_assistant.speak,
                                                args=(full_text,),
                                                daemon=True
                                            ).start()
                                        break
                                    try:
                                        event = json.loads(data_str)
                                        delta = event["choices"][0]["delta"].get("content", "")
                                        if delta:
                                            full_text += delta
                                            await manager.send_personal_message(
                                                json.dumps({"type": "assistant_delta", "delta": delta}),
                                                websocket
                                            )
                                    except Exception:
                                        # ignore malformed chunks
                                        pass
                    except Exception as e:
                        await manager.send_personal_message(
                            json.dumps({"type": "assistant_message", "message": f"Error: {e}"}),
                            websocket
                        )
                await stream_completion()
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
