import streamlit as st
import os
from dotenv import load_dotenv

# Import helper functions
from services.llm_helper import call_structured_json
# Import schemas
from schemas import RepoQuestionResponse, AppBootstrapperResponse

# Load environment variables (API keys)
load_dotenv()

def read_prompt(filename: str) -> str:
    """Reads a prompt from the prompts directory."""
    try:
        with open(f"prompts/{filename}", "r") as f:
            return f.read()
    except FileNotFoundError:
        return ""

# Page Config
st.set_page_config(page_title="AI Meta-App", layout="centered")

st.title("✨ AI Meta-App Setup")
st.write("Welcome to the starter repo! This app is here to help you learn about the repository and build your own ideas.")

# Create Two Tabs
tab1, tab2 = st.tabs(["📚 Learn the Repo", "🚀 Bootstrap your Idea"])

# ----------------- TAB 1: Learn the Repo -----------------
with tab1:
    st.subheader("Ask questions about this starter kit")
    st.write("Not sure where to start? Ask me how the code works!")
    
    repo_question = st.text_input("Your question:", placeholder="e.g. How does the llm_helper work?")
    
    if st.button("Ask Question", key="btn_q"):
        if not repo_question.strip():
            st.warning("Please enter a question.")
        else:
            with st.spinner("Analyzing repo..."):
                try:
                    instructions = read_prompt("1_repo_question.md")
                    full_prompt = f"System Instructions:\n{instructions}\n\nStudent Question:\n{repo_question}"
                    
                    # Call structured JSON with the RepoQuestionResponse schema
                    response: RepoQuestionResponse = call_structured_json(full_prompt, RepoQuestionResponse)
                    
                    st.success("Here's what I found:")
                    st.write("### Answer")
                    st.write(response.answer)
                    
                    st.write("### Files to look at")
                    for file in response.files_to_look_at:
                        st.markdown(f"- `{file}`")
                        
                    st.info(f"💡 **Next question you could ask:** {response.suggested_next_question}")
                    
                except Exception as e:
                    st.error(f"Something went wrong: {e}")

# ----------------- TAB 2: Bootstrap your Idea -----------------
with tab2:
    st.subheader("Turn your idea into code")
    st.write("Describe your app idea, and I'll write the exact prompt you should give to Antigravity to build it for you.")
    
    app_idea = st.text_area("Your App Idea:", height=150, placeholder="e.g. I want to build a tool that extracts action items from messy meeting notes.")
    
    if st.button("Generate Prompt", key="btn_idea"):
        if not app_idea.strip():
            st.warning("Please describe your idea first.")
        else:
            with st.spinner("Crafting your setup prompt..."):
                try:
                    instructions = read_prompt("2_app_builder.md")
                    full_prompt = f"System Instructions:\n{instructions}\n\nApp Idea:\n{app_idea}"
                    
                    # Call structured JSON with the AppBootstrapperResponse schema
                    response: AppBootstrapperResponse = call_structured_json(full_prompt, AppBootstrapperResponse)
                    
                    st.success(response.encouragement)
                    st.write(f"### Proposed App Name: {response.app_name}")
                    
                    st.write("📋 **Copy the prompt below and give it to Antigravity:**")
                    st.code(response.antigravity_prompt, language="markdown")
                    
                except Exception as e:
                    st.error(f"Something went wrong: {e}")
