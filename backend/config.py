import os
from dotenv import load_dotenv

# Load environment variables from a .env file
load_dotenv()

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")
MP_API_KEY = os.getenv("MP_API_KEY", "")

if not MISTRAL_API_KEY:
    raise ValueError("Missing MISTRAL_API_KEY. Please check your .env file.")
if not MP_API_KEY:
    raise ValueError("Missing MP_API_KEY for the Materials Project. Please check your .env file.")
