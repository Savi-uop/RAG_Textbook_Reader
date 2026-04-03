import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

print("Checking models available to your current key...")
for model in client.models.list():
    # This will show you every model name you are allowed to use
    print(f"ID: {model.name} | Capabilities: {model.supported_actions}")