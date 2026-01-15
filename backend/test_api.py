# backend/test_api.py
import requests
import json

# Test saving a prompt
prompt_data = {
    "title": "Test Prompt from Python",
    "content": "Write a story about a dragon learning to code",
    "category": "Creative",
    "tags": "story, dragon, coding"
}

response = requests.post("http://localhost:8000/api/prompts", json=prompt_data)
print("Save prompt response:", response.json())

# Test getting all prompts
response = requests.get("http://localhost:8000/api/prompts")
print("\nAll prompts:", json.dumps(response.json(), indent=2))