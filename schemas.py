from pydantic import BaseModel, Field

# This file is where you define the data structures (schemas) you want the AI to return.
# Think of it like a strict form the AI must fill out.

class RepoQuestionResponse(BaseModel):
    """Schema for answering questions about the repository."""
    answer: str = Field(description="The main answer to the question.")
    suggested_next_question: str = Field(description="A short, helpful follow-up question the student could ask.")
    files_to_look_at: list[str] = Field(description="List of filenames relevant to the student's question (e.g., ['app.py', 'README.md'])")

class AppBootstrapperResponse(BaseModel):
    """Schema for bootstrapping a new app from the student's idea."""
    app_name: str = Field(description="A catchy name for the student's idea.")
    antigravity_prompt: str = Field(description="The exact system prompt the student should use in Antigravity to build this app.")
    encouragement: str = Field(description="A short, encouraging sentence for the student.")
