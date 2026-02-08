from google import genai
from dotenv import load_dotenv
import os

# Load API key
load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')

# Create client
client = genai.Client(api_key=api_key)

# Test simple prompt
response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents='Say hello and confirm you are working!'
)

print(response.text)