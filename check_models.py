from google import genai
import os

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

print("Available Models:")
print("-" * 60)

for model in client.models.list():
    print(f"\nName: {model.name}")
    print(f"  Display Name: {model.display_name}")