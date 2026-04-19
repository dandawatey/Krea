import os
import base64
import json
from typing import TypeVar
from pydantic import BaseModel
from openai import OpenAI

# Configure OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

T = TypeVar("T", bound=BaseModel)


def call_with_image_structured(
    image_bytes: bytes,
    image_type: str,
    prompt: str,
    output_schema: type[T],
) -> T:
    """Analyze an image and return structured data using OpenAI Vision API.

    Args:
        image_bytes: Raw bytes of the image
        image_type: Image type ('jpeg', 'png', 'webp', etc.)
        prompt: Text prompt for analysis
        output_schema: Pydantic model for response validation

    Returns:
        Parsed response as the specified schema type
    """
    # Map image type to MIME type
    mime_map = {
        "jpeg": "image/jpeg",
        "jpg": "image/jpeg",
        "png": "image/png",
        "webp": "image/webp",
    }
    mime_type = mime_map.get(image_type.lower(), "image/jpeg")

    # Encode image as base64
    image_b64 = base64.standard_b64encode(image_bytes).decode("utf-8")

    # Create the request with vision
    response = client.chat.completions.create(
        model="gpt-4o",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{image_b64}",
                        },
                    },
                    {
                        "type": "text",
                        "text": f"{prompt}\n\nRespond with ONLY valid JSON. No markdown, no extra text.",
                    }
                ],
            }
        ],
    )

    # Parse the response
    response_text = response.choices[0].message.content

    # Extract JSON from response
    json_str = response_text
    if "```json" in response_text:
        json_str = response_text.split("```json")[1].split("```")[0].strip()
    elif "```" in response_text:
        json_str = response_text.split("```")[1].split("```")[0].strip()

    try:
        data = json.loads(json_str)
        return output_schema(**data)
    except (json.JSONDecodeError, ValueError) as e:
        raise ValueError(f"Failed to parse response: {str(e)}\nResponse: {response_text}")


def call_structured_json(prompt: str, schema: type[T]) -> T:
    """Generate structured JSON response using OpenAI.

    Args:
        prompt: Text prompt for generation
        schema: Pydantic model for response validation

    Returns:
        Parsed response as the specified schema type
    """
    # Append instruction to output JSON
    full_prompt = f"{prompt}\n\nRespond with ONLY valid JSON. No markdown, no extra text."

    response = client.chat.completions.create(
        model="gpt-4o",
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": full_prompt,
            }
        ],
    )

    response_text = response.choices[0].message.content

    # Extract JSON from response
    json_str = response_text
    if "```json" in response_text:
        json_str = response_text.split("```json")[1].split("```")[0].strip()
    elif "```" in response_text:
        json_str = response_text.split("```")[1].split("```")[0].strip()

    try:
        data = json.loads(json_str)
        return schema(**data)
    except (json.JSONDecodeError, ValueError) as e:
        raise ValueError(f"Failed to parse response: {str(e)}\nResponse: {response_text}")


def generate_product_image(prompt: str) -> str:
    """Generate an advertisement-style product image using DALL-E 3.

    Args:
        prompt: DALL-E style prompt for image generation

    Returns:
        URL of the generated image
    """
    response = client.images.generate(
        model="dall-e-3",
        prompt=prompt,
        n=1,
        size="1024x1024",
        quality="standard",
    )
    return response.data[0].url


def call_plain_text(prompt: str) -> str:
    """Generate plain text response using OpenAI.

    Args:
        prompt: Text prompt for generation

    Returns:
        Plain text response
    """
    response = client.chat.completions.create(
        model="gpt-4o",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )
    return response.choices[0].message.content
