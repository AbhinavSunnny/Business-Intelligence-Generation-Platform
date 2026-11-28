
import os

from dotenv import load_dotenv
from openai import OpenAI


# Load environment variables from .env
load_dotenv()


# Read API key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


# Check whether API key exists
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is missing. Check your .env file.")


# Initialize OpenAI client
client = OpenAI(
    api_key=OPENAI_API_KEY
)
