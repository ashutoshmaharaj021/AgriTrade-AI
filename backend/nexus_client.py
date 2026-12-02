import os

from dotenv import load_dotenv
from openai import OpenAI


# Load environment variables
load_dotenv()


# Read Nexus configuration
API_KEY = os.getenv("NEXUS_API_KEY")
BASE_URL = os.getenv("NEXUS_BASE_URL")


# Validate configuration
if not API_KEY:
    raise ValueError("NEXUS_API_KEY is missing from .env")

if not BASE_URL:
    raise ValueError("NEXUS_BASE_URL is missing from .env")


# Create Nexus API client
client = OpenAI(
    api_key=API_KEY,
    base_url=BASE_URL
)


def generate_text(prompt):

    response = client.chat.completions.create(
        model="gemma-4-e2b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content