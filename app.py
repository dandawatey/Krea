import streamlit as st
import os
from dotenv import load_dotenv

# Import our backend pipelines
from pipelines.repo_helper import run_repo_question
from pipelines.app_builder import run_app_builder

# Load environment variables (API keys)
load_dotenv()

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
                    # Run the entire repo-question backend pipeline
                    response = run_repo_question(repo_question)
                    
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
                    # Run the entire app-builder backend pipeline
                    response = run_app_builder(app_idea)
                    
                    st.success(response.encouragement)
                    st.write(f"### Proposed App Name: {response.app_name}")
                    
                    st.write("📋 **Copy the prompt below and give it to Antigravity:**")
                    st.code(response.antigravity_prompt, language="markdown")
                    
                except Exception as e:
                    st.error(f"Something went wrong: {e}")
