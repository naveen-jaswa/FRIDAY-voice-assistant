import os
from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs

load_dotenv()
key = os.getenv("ELEVENLABS_API_KEY")

if not key:
    print("ERROR: ELEVENLABS_API_KEY not found — check your .env file is named")
    print("exactly '.env' (not '.env.txt') and sits in this same folder.")
    raise SystemExit(1)

print(f"Loaded key: {key[:4]}...{key[-4:]} (length {len(key)})")

client = ElevenLabs(api_key=key)

response = client.voices.search()
for v in response.voices:
    print(f"{v.name!r:30} -> {v.voice_id}")
