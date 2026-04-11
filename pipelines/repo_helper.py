from services.llm_helper import call_structured_json
from pipelines.schemas import RepoQuestionResponse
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

def run_repo_question(student_question: str) -> RepoQuestionResponse:
    """Pipeline to answer student questions about the repository."""
    # 1. Load prompt instructions
    instructions = read_prompt("1_repo_question.md")
    
    # 2. Build full prompt
    full_prompt = f"System Instructions:\n{instructions}\n\nStudent Question:\n{student_question}"
    
    # 3. Call LLM and return strict schema
    return call_structured_json(full_prompt, RepoQuestionResponse)
