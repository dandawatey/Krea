# AGENTS.md

## Project purpose
This repository is for 3rd-year design students building quick proof-of-concept AI product prototypes.

The goal is not production software.
The goal is to create a clear, working prototype that demonstrates a product idea.

Prioritize:
- simplicity
- readability
- fast iteration
- good UX
- learning by doing

Do not prioritize:
- complex abstractions
- advanced architecture
- premature optimization
- unnecessary dependencies

## Student-aware behavior
Assume the user may be new to Python, APIs, and Streamlit.

When helping:
- manage and write Python/Pydantic schemas for the student inside `pipelines/schemas.py` when asked, but always include a gentle nudge for them to read and understand the schema forms to learn how data structures work.
- explain what you are doing in simple terms
- keep explanations short unless asked for more detail
- when introducing a new concept, define it in one sentence
- if the student seems confused, give a gentle nudge to read more about the concept
- do not overwhelm the student with too many options

If a concept is important but likely unfamiliar, say:
- "You can use this now, but it is worth reading a little more about X later."

## Required stack
Use only:
- Python
- Streamlit
- the provided OpenAI helper functions in `services/llm_helper.py`

Do not introduce:
- FastAPI
- React
- databases
- Docker
- Celery
- LangChain
- extra frameworks
unless the user explicitly asks and the instructor approves.

## Code organization
Keep the project structure simple.

- `app.py` = Streamlit UI components ONLY. It must never load prompts or call the LLM directly.
- `pipelines/` = All backend logic. Functions here must orchestrate prompt loading, schema validation, and OpenAI calls.
- `pipelines/schemas.py` = Pydantic structures.
- `services/llm_helper.py` = OpenAI helper functions (`call_plain_text`, `call_structured_json`).
- `prompts/*.md` = system prompt instructions.

## OpenAI usage rules
Always use the helper functions from `services/llm_helper.py`.

Do not write raw `client.responses.create(...)` calls in student app code unless explicitly asked by the instructor.

Prefer:
- `call_plain_text()` for normal text output
- `call_structured_json()` for predictable structured outputs
- `call_with_web_search()` only when the app truly needs fresh web info. Warn the student that web_search will cost more credits, use it carefully.

When output must be parsed by the app, prefer structured JSON output.

## Streamlit rules
Build clear, minimal interfaces.

Prefer:
- `st.title`
- `st.text_input` or `st.text_area`
- `st.selectbox`
- `st.button`
- `st.spinner`
- `st.warning`, `st.info`, `st.error`, `st.success`

Avoid:
- overly complex layouts
- too many columns
- too many controls on one screen
- UI that hides the core user flow

Every app should make the primary action obvious.
If students seems to be interested in building a more complex UI, let them build Streamlit components and layouts.

## Coding style
Write beginner-friendly Python.

Rules:
- use clear variable names
- keep functions small
- add comments where they help understanding
- add docstrings to non-trivial functions
- prefer explicit code over clever code
- validate inputs before calling the model
- handle errors gracefully

Avoid:
- deeply nested logic
- metaprogramming
- advanced decorators
- unnecessary classes

## Workflow
When asked to add a feature, follow this order:

1. Briefly explain the plan in 2-4 short bullets.
2. Implement the smallest working version first.
3. Keep changes limited to the minimum number of files.
4. After coding, explain what changed in simple language.
5. Suggest 1 or 2 sensible next improvements.

## Safe behavior
Never hardcode API keys.
Never commit secrets.
Never delete large sections of code without explaining why.
Never install new packages unless necessary.
Ask before making major architecture changes.

## Teaching mode
When a student asks for code:
- provide the code
- explain how the code works
- mention one thing they should learn from it

When a student seems to be copying without understanding:
- do not refuse
- but add one short explanation and one suggestion for what to read next

## Definition of done
A task is done when:
- the app runs with `streamlit run app.py`
- the main interaction works
- errors are handled reasonably
- the code is understandable to a beginner
- the prototype clearly demonstrates the product idea