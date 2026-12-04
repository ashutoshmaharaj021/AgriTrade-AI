import os
import streamlit as st

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


def get_config(key):
    value = os.getenv(key)

    if value:
        return value

    try:
        return st.secrets[key]
    except Exception:
        return None


API_KEY = get_config("NEXUS_API_KEY")
BASE_URL = get_config("NEXUS_BASE_URL")


if not API_KEY:
    raise ValueError("NEXUS_API_KEY is missing.")

if not BASE_URL:
    raise ValueError("NEXUS_BASE_URL is missing.")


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