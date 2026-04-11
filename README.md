# AI Prototype Starter Repo

This codebase is a starter kit for 3rd-year design students to build rapid, proof-of-concept AI product prototypes.  

The goal is to keep things simple, readable, and focused on demonstrating the product idea without getting bogged down in complex architecture.

---

## ✦ What you’re about to do

You’ll go from zero → running your own AI app in 3 simple phases:

1. **Set up your vibe coding station** ⚙️  
   (install tools like Antigravity + Git + Python)

2. **Prepare your project environment** 🧩  
   (install dependencies + connect to AI)

3. **Run your first prototype** ✨  
   (see your idea come alive in the browser)

---

## Tech Stack
- **Git**: Saves your work securely
- **Python**: Programming language  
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

### 2. Install Git 🌳

Git lets you save your progress and go back in time if you break something.

#### macOS
- Open your terminal and run: `git --version`
- If it's not installed, a window will pop up asking if you want to install the "Command Line Developer Tools." Click **Install**.

#### Windows
- Go to: https://gitforwindows.org/
- Click **Download** and run the installer. 
- Keep clicking **Next** to accept all the default settings (they are perfect as-is).

---

### 3. Install Python 🐍

Python runs your app behind the scenes.

- Go to: https://www.python.org/downloads/release/python-31313/
- Scroll down and download the installer for macOs or windows

#### Windows (read carefully ⚠️)

- During install:
  - ✅ Check **“Add Python to PATH”**
  - Then click Install  

- If “Add to PATH” is NOT available (common issue)

No worries—do this:

1. Install Python normally  
2. Open **PowerShell**
3. Run:
   ```powershell
   setx PATH "$($env:PATH);C:\Users$env:USERNAME\AppData\Local\Programs\Python\Python311\Scripts;C:\Users$env:USERNAME\AppData\Local\Programs\Python\Python311"
   ```

4. Restart Antigravity

---

### Quick sanity check 🔍

Open terminal in Antigravity and run:

```bash
python --version
```
or try
```bash
python3 --version
```

You should see something like:

```text
Python 3.13.13
```

---

## Setup Instructions

1. **Clone this project in Antigravity** 🪐  
   - Open your Antigravity terminal.
   - Make a new folder in your home directory and go into it:
     ```bash
     mkdir ~/projects
     cd ~/projects
     ```
   - Copy the clone command from the GitHub page and run it:
     ```bash
     git clone https://github.com/rahul-lp/ai-design-prototype-bootstrap.git
     ```
   - Enter the cloned directory:
     ```bash
     cd ai-design-prototype-bootstrap
     ```
   - Open this new folder as your workspace in Antigravity.

2. **Create virtual environment** 🧪 
   Virtual environment is a safe space for python libraries you install, so it does not interfere with other software in your laptop. 

   Run:
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment** 🔌  

   For Mac/Linux:
   ```bash
   source venv/bin/activate
   ```

   For Windows:
   ```bash
   venv\Scripts\activate
   ```

4. **Install requirements** 📦  

   ```bash
   pip install -r requirements.txt
   ```

5. **Add OpenAI API key** 🧠  
   Copy the `.env.example` file to create a new `.env` file, and paste your key inside it:

   ```bash
   cp .env.example .env
   ```

6. **Run the prototype** ✨  

   ```bash
   streamlit run app.py
   ```

---

## ✦ First Run (what should happen)

- A browser tab opens automatically  
- You see a simple app interface  
- You can enter an idea + input and get a response  

If that works → you’re set 🎉

---

## If Something Breaks (totally normal)

- **Make sure your virtual environment is activated** 
- Try `python3` instead of `python`  
- Check `.env` exists (not just `.env.example`)  
- Re-run `pip install -r requirements.txt`  

---

## Project Structure

- `app.py`: The main Streamlit application UI. This code strictly handles the frontend, buttons, and layouts.
- `pipelines/`: The backend folder. Files here wire together the prompt loading, schema parsing, and model calls.
- `pipelines/schemas.py`: Where strict data structures (Pydantic BaseModels) are kept.
- `prompts/`: A folder storing system prompt given to the AI. Edit these Markdown files to change its overall behavior.
- `services/llm_helper.py`: Built-in helper functions to call OpenAI.
*Note: Always use `call_plain_text()` or `call_structured_json()` from this helper rather than raw API calls.*
- `requirements.txt`: Minimal list of required packages

---

## Working with Antigravity

Think of Antigravity as your AI collaborator.

When asking it to build features, keep this in mind

Try to:
- describe what you want in plain language  
- ask for you main one feature  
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

When building apps with AI, think about what you should do and what Antigravity should handle. You design the experience, the AI handles the wiring.

**Follow this 3-Step Workflow:**

1. **Focus on the Prompts (The "Creative" Part)**  
   Open the `prompts/` folder and create a `.md` file for each step of your reasoning pipeline. Tweak the wording, rules, and tone in plain English until the AI behaves exactly how you want.

2. **Focus on the Interface (The "UX" Part)**  
   Sketch or describe how you want the Streamlit app to look. Do you want a sidebar? Two input fields? A status indicator?

3. **Delegate the Wiring & Data Structures (The "Engineering" Part)**  
   Instead of writing Python code, simply tell Antigravity something like:  
   > *"I have a two-step pipeline. First, use `prompts/analyze.md` and grab a list of topics. Then, pass those topics into `prompts/draft.md` and output a final paragraph. Please wire this up in a new `pipelines/my_feature.py` script, define the Pydantic schemas, and hook it up to the buttons in `app.py`."*