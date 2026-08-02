# 🎤 PresentPro

## Learn. Practice. Present.

PresentPro is an AI presentation coach built with Python and the Groq API. It helps students learn machine learning topics, prepare presentation outlines, and practice before presenting.

---

## Features

- Explain machine learning topics
- Generate presentation outlines
- Generate practice questions
- Gradio web interface
- Function calling
- Domain guardrails
- Automatic retry handling

---

## Technologies

- Python
- Groq API (openai/gpt-oss-20b)
- Gradio
- Function Calling
- JSON

---

## Installation

Install the required packages:

```bash
pip install -r requirements.txt
```

Create a `.env` file and add your API key:

```text
GROQ_API_KEY=YOUR_KEY
```

---

## Run

Start the application with:

```bash
python app.py
```

The Gradio interface will open in your browser.

---

## Files

- `agent.py` – main agent logic
- `app.py` – Gradio frontend
- `tools.py` – Python tools
- `topics.json` – machine learning topics
- `requirements.txt` – project dependencies

---

## Example Requests

- Explain Random Forest.
- Create a 5-minute presentation about CNN.
- Give me medium practice questions about Transformers.

---

## Homework 3 Updates

For Homework 3, I added:

- A Gradio frontend
- Domain guardrails to keep the assistant focused on machine learning topics
- Automatic retry handling for temporary API failures
- UI improvements