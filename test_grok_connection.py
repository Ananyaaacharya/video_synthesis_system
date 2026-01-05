import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_groq_api():
    """Test if Groq API is accessible"""
    
    api_key = os.getenv('GROQ_API_KEY')
    
    if not api_key:
        print("❌ GROQ_API_KEY not found in .env file")
        return False
    
    print("✓ API key found")
    print(f"  Key starts with: {api_key[:10]}...")
    
    # Test API call
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    # Try current Groq models (as of 2024)
    # Options: "llama-3.1-70b-versatile", "llama-3.1-8b-instant", "gemma2-9b-it"
    payload = {
        "model": "llama-3.3-70b-versatile",  # Current recommended model
        "messages": [
            {
                "role": "user",
                "content": "Say 'Hello, connection successful!' and nothing else."
            }
        ],
        "max_tokens": 50,
        "temperature": 0.7
    }
    
    try:
        print("\nTesting API connection...")
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        print(f"Status code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            message = data['choices'][0]['message']['content']
            print(f"✓ API Response: {message}")
            print("\n✓✓✓ Groq API is working correctly! ✓✓✓")
            return True
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_groq_api()