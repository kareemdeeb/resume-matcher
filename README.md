# Resume Matcher

An AI-powered web app that scores how well your resume matches a job description and gives section-by-section rewrite suggestions. Built with Streamlit and the Anthropic Claude API.

![Resume Matcher screenshot](assets/screenshot.png)

## What it does

Paste a job description, upload your resume PDF, and click Analyze. The app returns:

- A 0–100 match score
- Specific keywords missing from your resume
- Skills and experiences from the resume that strongly align
- Section-by-section rewrite suggestions with concrete edits

The goal is to turn vague advice like "tailor your resume to the job" into a list of specific, actionable changes.

## Tech stack

- **Python 3** — application language
- **Streamlit** — web UI framework
- **pdfplumber** — PDF text extraction
- **Anthropic Claude API** (Haiku 4.5) — resume/JD analysis
- **python-dotenv** — environment variable management

## Architecture

The app has four logical layers:

1. **UI layer** (Streamlit) — captures uploaded PDF and pasted job description, renders results
2. **Text extraction** (pdfplumber) — pulls text from the PDF
3. **AI layer** (Anthropic SDK) — sends a structured prompt to Claude and receives JSON back
4. **Parsing layer** — defensively cleans Claude's output (stripping markdown fences if present) and parses it as JSON

The prompt asks Claude to return a strict JSON schema with `score`, `missing_keywords`, `strong_matches`, and `rewrite_suggestions`. Asking for structured output instead of prose makes rendering trivial and keeps the UI code simple.

## Running locally

```bash
git clone https://github.com/kareemdeeb/resume-matcher.git
cd resume-matcher
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:
You can get an API key at [console.anthropic.com](https://console.anthropic.com).

Then run:

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

## Design notes

- **JSON-mode prompting**: the prompt specifies an exact output schema and forbids markdown fences. The parser still strips fences defensively because LLM output is non-deterministic.
- **Caching PDF extraction**: `@st.cache_data` keys on the PDF bytes so re-runs triggered by other UI changes don't re-extract the same file.
- **Defensive parsing**: every layer (PDF extraction, JSON parsing, API call) has a fallback path so failures show a useful error instead of a stack trace.
- **Haiku over Sonnet**: this task is well-scoped enough that Haiku 4.5 produces quality results at a fraction of the cost. Easy to swap models if needed.

## Limitations

- Doesn't OCR scanned/image PDFs (pdfplumber requires real text in the PDF)
- Resumes built from LaTeX templates with FontAwesome icons produce noisy extracted text (e.g. `(cid:131)` artifacts), but Claude reads past these without issue
- Each analysis costs roughly $0.01 in API credits

## Author

Built by [Kareem Deeb](https://linkedin.com/in/abdulkareem-deeb-513009332), Computer Engineering at McMaster University.
