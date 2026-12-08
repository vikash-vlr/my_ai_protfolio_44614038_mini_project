
import os

import streamlit as st
from dotenv import load_dotenv
from groq import (
    Groq,
    APIError,
    APIConnectionError,
    APIStatusError,
    AuthenticationError,
    RateLimitError,
)

load_dotenv()

GROQ_MODEL = "openai/gpt-oss-120b"


class GroqConfigurationError(Exception):
    pass


def get_groq_api_key():
    api_key = None

    try:
        api_key = st.secrets.get("GROQ_API_KEY")
    except Exception:
        pass

    if not api_key:
        api_key = os.getenv("GROQ_API_KEY")

    if not api_key or not api_key.strip():
        raise GroqConfigurationError(
            "GROQ_API_KEY is missing. Add it to .env or Streamlit Secrets."
        )

    return api_key.strip()


def get_groq_client():
    return Groq(
        api_key=get_groq_api_key(),
        timeout=60.0,
        max_retries=2,
    )


def generate_with_groq(
    prompt,
    system_prompt="You are a helpful software release assistant.",
    model=GROQ_MODEL,
):
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("The prompt cannot be empty.")

    try:
        client = get_groq_client()

        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            max_completion_tokens=4096,
        )

        if not response.choices:
            raise RuntimeError("Groq returned no response choices.")

        result = response.choices[0].message.content

        if not result or not result.strip():
            raise RuntimeError("Groq returned an empty response.")

        return result.strip()

    except GroqConfigurationError:
        raise

    except AuthenticationError:
        raise RuntimeError(
            "Invalid Groq API key. Check your API key."
        ) from None

    except RateLimitError:
        raise RuntimeError(
            "Groq rate limit reached. Try again later."
        ) from None

    except APIConnectionError:
        raise RuntimeError(
            "Unable to connect to Groq. Check your internet."
        ) from None

    except APIStatusError as error:
        raise RuntimeError(
            f"Groq API error. HTTP status: {error.status_code}"
        ) from None

    except APIError:
        raise RuntimeError(
            "A Groq API error occurred."
        ) from None

    except ValueError:
        raise

    except RuntimeError:
        raise

    except Exception:
        raise RuntimeError(
            "Unexpected error while communicating with Groq."
        ) from None
