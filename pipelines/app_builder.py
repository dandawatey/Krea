from services.llm_helper import call_structured_json
from pipelines.schemas import AppBootstrapperResponse
import os

def read_prompt(filename: str) -> str:
    """Reads a prompt from the prompts directory."""
    try:
        # Resolve path relative to the project root
        base_dir = os.path.dirname(os.path.dirname(__file__))
        path = os.path.join(base_dir, "prompts", filename)
        with open(path, "r") as f:
            return f.read()
    except FileNotFoundError:
        return ""

def run_app_builder(app_idea: str) -> AppBootstrapperResponse:
    """Pipeline to bootstrap an Antigravity prompt for the student's idea."""
    # 1. Load prompt instructions
    instructions = read_prompt("2_app_builder.md")
    
    # 2. Build full prompt
    full_prompt = f"System Instructions:\n{instructions}\n\nApp Idea:\n{app_idea}"
    
    # 3. Call LLM and return strict schema
    return call_structured_json(full_prompt, AppBootstrapperResponse)
