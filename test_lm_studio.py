import requests
import json
import sys

def test_lm_studio_connection(url: str = "http://127.0.0.1:1234"):
    """Test connection to LM Studio"""
    print("🧪 Testing LM Studio Connection...")
    print(f"📍 URL: {url}")
    print("-" * 50)
    
    try:
        # Test basic connection
        print("1️⃣ Testing basic connection...")
        response = requests.get(f"{url}/v1/models", timeout=5)
        
        if response.status_code == 200:
            print("✅ Basic connection successful!")
            models = response.json()
            if 'data' in models and models['data']:
                print(f"📋 Available models: {len(models['data'])}")
                for model in models['data']:
                    print(f"   - {model.get('id', 'Unknown')}")
            else:
                print("⚠️  No models found")
        else:
            print(f"❌ Basic connection failed: {response.status_code}")
            return False
        
        # Test chat completion
        print("\n2️⃣ Testing chat completion...")
        payload = {
            "messages": [
                {
                    "role": "user",
                    "content": "Hello! This is a test message. Please respond with 'Connection test successful!'"
                }
            ],
            "temperature": 0.7,
            "max_tokens": 50,
            "stream": False
        }
        
        response = requests.post(
            f"{url}/v1/chat/completions",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            if 'choices' in result and result['choices']:
                message = result['choices'][0]['message']['content']
                print("✅ Chat completion successful!")
                print(f"🤖 Response: {message}")
            else:
                print("❌ Chat completion failed: No response content")
                return False
        else:
            print(f"❌ Chat completion failed: {response.status_code}")
            print(f"Error: {response.text}")
            return False
        
        print("\n🎉 All tests passed! LM Studio is ready for voice assistant.")
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to LM Studio")
        print("💡 Make sure:")
        print("   - LM Studio is running")
        print("   - Server is started on port 1234")
        print("   - A model is loaded and running")
        return False
        
    except requests.exceptions.Timeout:
        print("❌ Connection timeout")
        print("💡 The model might be too slow or not responding")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def main():
    """Main function to run the test"""
    print("🎤 LM Studio Connection Test")
    print("=" * 50)
    
    # Test default URL
    success = test_lm_studio_connection()
    
    if not success:
        print("\n🔧 Troubleshooting Tips:")
        print("1. Open LM Studio")
        print("2. Load a model (e.g., Llama 2, Mistral, etc.)")
        print("3. Click 'Start Server'")
        print("4. Make sure the server is running on port 1234")
        print("5. Run this test again")
        
        # Ask if user wants to try a different URL
        try:
            custom_url = input("\n🔗 Try different URL? (e.g., http://localhost:1234): ").strip()
            if custom_url:
                print(f"\n🔄 Testing custom URL: {custom_url}")
                test_lm_studio_connection(custom_url)
        except KeyboardInterrupt:
            print("\n👋 Test cancelled")
    
    print("\n" + "=" * 50)
    if success:
        print("🚀 Ready to run voice assistant!")
        print("💡 Run: python simple_voice_assistant.py")
    else:
        print("❌ Please fix LM Studio connection before running voice assistant")

if __name__ == "__main__":
    main()
