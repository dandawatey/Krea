# AI Prototype Starter Repo

This repository is a starter kit for 3rd-year design students to build rapid, proof-of-concept AI product prototypes.  

The goal is to keep things simple, readable, and focused on demonstrating the product idea without getting bogged down in complex architecture.

---

## ✦ What you’re about to do

You’ll go from zero → running your own AI app in 3 simple phases:

1. **Set up your vibe coding station** ⚙️  
   (install tools like Antigravity + Python)

2. **Prepare your project environment** 🧩  
   (install dependencies + connect to AI)

3. **Run your first prototype** ✨  
   (see your idea come alive in the browser)

---

## Tech Stack
- **Python**: Core logic  
- **Streamlit**: Fast, easy-to-use user interface  
- **OpenAI**: AI models via an async helper library  

---

## ✦ Step 0: Install Required Tools (one-time setup)

Before anything else, install these:

### 1. Install Antigravity 🪐
This is your AI-powered coding environment.

- Download and install Antigravity  
- Open it and sign in with your google account
- You’ll use this for everything in the course  

---

### 2. Install Python 🐍

Python runs your app behind the scenes.

#### macOS
- Go to: https://www.python.org/downloads/  
- Install Python 3.10 or newer  

Optional (cleaner setup):

brew install python

---

#### Windows (read carefully ⚠️)

- Go to: https://www.python.org/downloads/  
- Download Python 3.10+  
- During install:
  - ✅ Check **“Add Python to PATH”**
  - Then click Install  

---

##### If “Add to PATH” is NOT available (common issue)

No worries—do this:

1. Install Python normally  
2. Open **PowerShell**
3. Run:

setx PATH “$($env:PATH);C:\Users$env:USERNAME\AppData\Local\Programs\Python\Python311\Scripts;C:\Users$env:USERNAME\AppData\Local\Programs\Python\Python311"

4. Restart Antigravity

---

### Quick sanity check 🔍

Open terminal in Antigravity and run:

python –version

You should see something like:

Python 3.10+

---

## Setup Instructions

1. **Open repo in Antigravity** 🪐  
   Start your development session in the Antigravity IDE.

2. **Create virtual environment** 🧪  
   Run:

python -m venv venv

3. **Activate it** 🔌  

For Mac/Linux:
source venv/bin/activate

For Windows:
venv\Scripts\activate

4. **Install requirements** 📦  

pip install -r requirements.txt

5. **Add OpenAI API key** 🧠  
Open `.env` and paste your key:
OPENAI_API_KEY=your-key-here

6. **Run the prototype** ✨  

streamlit run app.py

---

## ✦ First Run (what should happen)

- A browser tab opens automatically  
- You see a simple app interface  
- You can enter an idea + input and get a response  

If that works → you’re set 🎉

---

## If Something Breaks (totally normal)

- Try `python3` instead of `python`  
- Make sure your virtual environment is activated  
- Check `.env` exists (not just `.env.example`)  
- Re-run `pip install -r requirements.txt`  

---

## Project Structure

- `app.py`: The main Streamlit application UI. Keep this file simple!  
- `prompts/app_instructions.md`: The system prompt given to the AI. Edit this to change its overall behavior.  
- `services/llm_helper.py`: Built-in helper functions to call OpenAI.  
*Note: Always use `call_plain_text()` or `call_structured_json()` from this helper rather than raw API calls.*  
- `requirements.txt`: Minimal list of required packages  

---

## Working with Antigravity

Think of Antigravity as your AI collaborator.

When asking it to build features:

- "Please describe the feature briefly before writing code."  
- "Give me the smallest working version first."  
- "Explain this code simply."  
- "Keep things beginner-friendly."  

Try to:
- describe what you want in plain language  
- build one feature at a time  
- avoid overcomplicating  

Avoid:
- complex frameworks  
- databases  
- deep class structures  

Remember, we are building quick, readable prototypes ✨

---

## ✦ Final note

You are not trying to build a perfect app.

You are trying to:
- express an idea  
- test it quickly  
- learn by building  

If something feels confusing → ask the AI to explain it. That’s part of the process.

---

## ✦ The Design Student Workflow

When building apps with AI, think about **Separation of Concerns**. You design the experience, the AI handles the wiring.

**Follow this 3-Step Workflow:**

1. **Focus on the Prompts (The "Creative" Part)**  
   Open the `prompts/` folder and create a `.md` file for each step of your reasoning pipeline. Tweak the wording, rules, and tone in plain English until the AI behaves exactly how you want.
2. **Focus on the Interface (The "UX" Part)**  
   Sketch or describe how you want the Streamlit app to look. Do you want a sidebar? Two input fields? A status indicator?
3. **Delegate the Wiring & Data Structures (The "Engineering" Part)**  
   Instead of writing Python code, simply tell Antigravity something like:  
   > *"I have a two-step pipeline. First, use `prompts/analyze.md` and grab a list of topics. Then, pass those topics into `prompts/draft.md` and output a final paragraph. Please wire this up in `app.py` and manage the necessary structured outputs in `schemas.py` for me."*