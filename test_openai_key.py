#!/usr/bin/env python3
"""
Test script for OpenAI API key validation and quota checking.
"""

import os
import sys
from openai import OpenAI

def test_openai_api_key(api_key):
    """Test if the OpenAI API key is valid and has quota."""
    print("🔑 Testing OpenAI API Key...")
    print("=" * 50)
    
    # Initialize client
    client = OpenAI(api_key=api_key)
    
    try:
        # Test 1: Simple completion request
        print("📡 Testing API connectivity...")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hello, this is a test. Please respond with 'API works!'"}],
            max_tokens=10
        )
        
        print("✅ API Key is VALID and ACTIVE!")
        print(f"📝 Response: {response.choices[0].message.content}")
        print(f"💰 Usage - Prompt tokens: {response.usage.prompt_tokens}, Completion tokens: {response.usage.completion_tokens}")
        
        # Test 2: Check available models
        print("\n🔍 Checking available models...")
        models = client.models.list()
        available_models = [model.id for model in models.data if 'gpt' in model.id]
        print(f"📋 Available GPT models: {available_models[:5]}...")  # Show first 5
        
        return True
        
    except Exception as e:
        error_str = str(e)
        print("❌ API Key test FAILED!")
        
        if "429" in error_str:
            print("🚨 Error 429: Rate limit or quota exceeded")
            if "insufficient_quota" in error_str:
                print("💳 ISSUE: Your API key has insufficient quota/credits")
                print("🔧 SOLUTION: Add billing details and credits to your OpenAI account")
                print("🌐 Go to: https://platform.openai.com/account/billing")
            else:
                print("⏱️  ISSUE: Rate limiting - too many requests")
                print("🔧 SOLUTION: Wait a moment and try again")
        elif "401" in error_str:
            print("🔐 ISSUE: Invalid API key")
            print("🔧 SOLUTION: Check your API key is correct")
        else:
            print(f"🐛 Unexpected error: {error_str}")
        
        return False

def main():
    print("🚀 OpenAI API Key Tester")
    print("=" * 50)
    
    # Get API key from command line argument
    if len(sys.argv) != 2:
        print("❌ Usage: python test_openai_key.py YOUR_API_KEY")
        print("📝 Example: python test_openai_key.py sk-proj-...")
        sys.exit(1)
    
    api_key = sys.argv[1]
    
    # Validate API key format
    if not api_key.startswith(('sk-', 'sk-proj-')):
        print("❌ Invalid API key format. Should start with 'sk-' or 'sk-proj-'")
        sys.exit(1)
    
    # Test the API key
    if test_openai_api_key(api_key):
        print("\n🎉 SUCCESS: Your API key is working perfectly!")
        print("✅ You can now use this key in your application")
        
        # Show how to set it in environment
        print("\n🔧 To use this key in your application:")
        print("1. Add to .env file:")
        print(f"   OPENAI_API_KEY={api_key}")
        print("2. Or export as environment variable:")
        print(f"   export OPENAI_API_KEY='{api_key}'")
        
    else:
        print("\n🛠️  NEXT STEPS:")
        print("1. Check your OpenAI account billing: https://platform.openai.com/account/billing")
        print("2. Add payment method and credits if needed")
        print("3. Wait a few minutes and try again")
        print("4. If still failing, regenerate your API key")

if __name__ == "__main__":
    main()