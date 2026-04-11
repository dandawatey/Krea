from typing import Any, Dict, List, TypeVar

from openai import AsyncOpenAI
from pydantic import BaseModel

import os
import asyncio

StructuredOutputT = TypeVar("StructuredOutputT", bound=BaseModel)

def fetch_client() -> AsyncOpenAI:
    """Create an AsyncOpenAI client using configured API key."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is missing")
    return AsyncOpenAI(api_key=api_key)


def get_model() -> str:
    """Return the default model name for runtime agent calls."""
    return os.environ.get("OPENAI_MODEL_NAME", "gpt-5.4-mini")


async def openai_with_tools(
    client: AsyncOpenAI,
    model: str,
    input_items: List[Dict[str, Any]],
    agent_tools: List[Dict[str, Any]],
    previous_response_id: str | None = None,
) -> Any:
    """Call Responses API with tools enabled."""
    try:
        request: Dict[str, Any] = {
            "model": model,
            "tools": agent_tools,
            "tool_choice": "auto",
            "input": input_items,
            "parallel_tool_calls": False,
        }
        if previous_response_id:
            request["previous_response_id"] = previous_response_id
        return await client.responses.create(
            **request,
        )
    except Exception as exc:
        print("Error during OpenAI API call with tools: %s", exc)
        raise


async def openai_without_tools(
    client: AsyncOpenAI,
    model: str,
    input_data: Any,
) -> str:
    """Call Responses API without tool definitions and return output text."""
    print("Calling responses.create: model=%s", model)
    try:
        response = await client.responses.create(
            model=model,
            input=input_data,
        )
        return response.output_text
    except Exception as exc:
        print("Error during OpenAI API call without tools: %s", exc)
        raise


async def openai_without_tools_structured(
    client: AsyncOpenAI,
    model: str,
    input_data: Any,
    output_schema: type[StructuredOutputT],
    previous_response_id: str | None = None,
) -> tuple[StructuredOutputT, str, Any]:
    """Call Responses API with Structured Outputs and return parsed + raw text."""
    print("Calling responses.parse: model=%s schema=%s", model, output_schema.__name__)
    try:
        request: Dict[str, Any] = {
            "model": model,
            "input": input_data,
            "text_format": output_schema,
        }
        if previous_response_id:
            request["previous_response_id"] = previous_response_id
        response = await client.responses.parse(**request)
        parsed_output = response.output_parsed
        if parsed_output is None:
            raise ValueError("OpenAI structured output did not produce a parsed response")
        raw_output = response.output_text or parsed_output.model_dump_json()
        return parsed_output, raw_output, response
    except Exception as exc:
        print("Error during OpenAI structured API call: %s", exc)
        raise


async def openai_with_builtin_web_search_structured(
    client: AsyncOpenAI,
    model: str,
    instructions: str,
    input_data: Any,
    output_schema: type[StructuredOutputT],
    *,
    allowed_domains: list[str] | None = None,
) -> tuple[StructuredOutputT, str, Any]:
    """Call Responses API with built-in web search and structured output."""
    print("Calling responses.parse with web search: model=%s schema=%s", model, output_schema.__name__)
    try:
        web_search_tool: Dict[str, Any] = {"type": "web_search"}
        if allowed_domains:
            web_search_tool["filters"] = {"allowed_domains": allowed_domains}
        response = await client.responses.parse(
            model=model,
            reasoning={"effort": "low"},
            tools=[web_search_tool],
            tool_choice="auto",
            include=["web_search_call.action.sources"],
            input=input_data,
            instructions=instructions,
            text_format=output_schema,
        )
        parsed_output = response.output_parsed
        if parsed_output is None:
            raise ValueError("OpenAI structured web search did not produce a parsed response")
        raw_output = response.output_text or parsed_output.model_dump_json()
        return parsed_output, raw_output, response
    except Exception as exc:
        print("Error during OpenAI web search helper API call: %s", exc)
        raise


def call_plain_text(prompt: str) -> str:
    """Beginner-friendly synchronous helper for plain text responses."""
    client = fetch_client()
    return asyncio.run(openai_without_tools(client, get_model(), prompt))


def call_structured_json(prompt: str, schema: type[StructuredOutputT]) -> StructuredOutputT:
    """Beginner-friendly synchronous helper for structured JSON responses."""
    client = fetch_client()
    parsed, _, _ = asyncio.run(openai_without_tools_structured(client, get_model(), prompt, schema))
    return parsed
