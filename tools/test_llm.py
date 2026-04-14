import os
from llm_client import LLMClient

def test_connection():
    api_key = os.getenv("LLM_API_KEY")
    base_url = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
    model = os.getenv("LLM_MODEL", "deepseek-reasoner")
    
    print(f"Testing connection with:")
    print(f"  Base URL: {base_url}")
    print(f"  Model: {model}")
    print(f"  API Key: {'set' if api_key else 'NOT SET'}")
    
    if not api_key:
        print("\nError: LLM_API_KEY is not set.")
        return

    client = LLMClient()
    try:
        print("\nSending a test message to DeepSeek...")
        response = client.chat("你好，请回复'连接成功'。", system_prompt="你是一个测试助手。")
        print(f"Response: {response}")
    except Exception as e:
        print(f"Connection failed: {e}")

if __name__ == "__main__":
    test_connection()
