# Maths Mirror — Class 10 Socratic Maths Tutor

**Maths Mirror** is a mobile-friendly web prototype built for Class 10 students. Instead of printing a complete worked solution that a student copies and forgets, Maths Mirror reads a student's handwritten attempt, asks them to confirm the transcription, pinpoints **only the first invalid transition ("the first wobble")**, and coaches them with targeted hints and questions to repair their own reasoning.

---

## Key Teaching Approach: "Find the First Wobble"

1. **Read & Confirm (`Read`):** In Live Photo Mode, a multimodal Gemini model transcribes the question and ordered steps while flagging ambiguous handwriting instead of guessing. The student can edit any line before analysis begins.
2. **Isolate One Line (`Find the first wobble`):** A good teacher points to a single line in a notebook. Maths Mirror identifies only the earliest broken transition—even if later lines follow consistently from that mistake—and withholds the corrected equation and final answer.
3. **Adaptive Scaffolding (`Try a repair`):**
   - If the student **gets it quickly**, one concise hint and guiding question let them submit a corrected step.
   - If the student clicks **"I'm still confused"**, the tutor switches to a simpler concrete representation (such as splitting `2(x + 3)` into two physical bags) and asks a smaller check-in question instead of repeating the same rule.
4. **Incremental Momentum (`Check your reasoning`):** Once a step is repaired, Maths Mirror acknowledges the progress and prompts the student to work out the next step themselves.
5. **Bilingual Support:** Tutor explanations, hints, and questions are available in **English** and **Hindi (हिन्दी)** while keeping mathematical notation unchanged.

---

## What Works Without an API Key vs. With an API Key

| Feature | Without API Key (Offline Mode) | With `GEMINI_API_KEY` (Live Mode) |
| :--- | :--- | :--- |
| **Demo Student 1 ("Gets it quickly")** | Fully interactive offline sample walkthrough | Fully interactive |
| **Demo Student 2 ("Needs another explanation")** | Fully interactive adaptive scaffolding walkthrough | Fully interactive |
| **English & Hindi UI + Tutor Switching** | Fully supported | Fully supported |
| **Upload Validation (type, size, corruption checks)** | Active | Active |
| **Multimodal Handwriting OCR & Live Wobble Diagnosis** | Shows clear setup instructions (never fakes OCR) | Active via Google Gen AI SDK |

> **Transparency Note:** Offline walkthroughs are clearly labeled in the UI as built-in sample cases and never claim to have read an uploaded image.

---

## Project Structure

```text
maths-mirror-tutor/
├── app.py                        # Streamlit mobile-friendly web interface
├── src/
│   ├── config.py                 # Environment & Streamlit secrets loader
│   ├── schemas.py                # Pydantic models for structured AI outputs
│   ├── validation.py             # Image upload checks & step text parser
│   ├── ai_provider.py            # Google Gen AI SDK wrapper with error handling
│   ├── demo_data.py              # Offline sample walkthroughs for both demo students
│   ├── tutor_engine.py           # Framework-independent tutoring state machine
│   └── ui_copy.py                # English & Hindi interface strings
├── tests/
│   ├── test_validation_and_schemas.py
│   └── test_offline_demos_and_tutor.py
├── scripts/
│   └── package_zip.py            # Builds dist/maths-mirror-tutor.zip without secrets
├── docs/
│   └── demo-script.md            # Timed <5 minute screen-recording plan
├── requirements.txt
├── pyproject.toml
├── .env.example
└── .gitignore


## 🎥 Project Demo Video

Watch the complete demonstration of our AI Math Tutor:

[▶️ Watch Project Demo](https://drive.google.com/file/d/1uDLezzicXVt1WOtlU6TlRpc-a_M-ltEC/view?usp=drive_link))

## 📌 Project Description

AI Math Tutor is an intelligent educational assistant designed to help students solve mathematical problems and understand their mistakes.

### ✨ Key Features
- Upload images of mathematical questions.
- Analyze handwritten student solutions.
- Identify the first incorrect mathematical step.
- Provide hints to correct mistakes.
- Guide students through step-by-step reasoning.

### 🛠️ Technology Stack
- Python
- Streamlit
- AI / OCR
- Image Processing
