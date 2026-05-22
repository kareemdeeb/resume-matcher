# Resume Matcher

A web app that compares your resume against a job description and tells you what's missing. Built with Streamlit and the Claude API.

![Resume Matcher screenshot](assets/screenshot.png)

## Why I built this

I was applying to co-op postings and kept hearing "tailor your resume to the job." Useful advice in theory, useless in practice when you don't know what to change. I wanted something that would just tell me: here's what's missing, here's what to rewrite.

So I built it.

## What it does

Upload a resume PDF, paste a job description, click Analyze. You get back:

- A match score from 0 to 100
- Keywords from the JD that aren't in your resume
- Skills and experiences from your resume that line up
- Section-by-section rewrite suggestions

The score isn't meant to be precise. It's a sanity check. The useful part is the missing keywords and the rewrite suggestions.

## Stack

- Python 3
- Streamlit for the UI
- pdfplumber for PDF text extraction
- Anthropic Claude API (Haiku 4.5)

## How it works

Four pieces:

1. Streamlit handles the upload, the text input, and rendering the results
2. pdfplumber pulls text out of the uploaded PDF
3. The resume text and JD get wrapped in a prompt and sent to Claude
4. Claude returns JSON, which gets parsed and rendered

The prompt asks for a specific JSON schema (score, missing_keywords, strong_matches, rewrite_suggestions). Asking for structured output instead of a paragraph of analysis makes the rendering simple and avoids parsing English.

Claude doesn't always follow the "no code fences" rule in the prompt, so the parser strips markdown fences defensively before calling `json.loads`. LLM output is non-deterministic and you can't rely on it being perfectly shaped.

## Running it

```bash
git clone https://github.com/kareemdeeb/resume-matcher.git
cd resume-matcher
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Add a `.env` file:
Then:

```bash
streamlit run app.py
```

Open `http://localhost:8501`.

## Notes

A few choices worth mentioning:

- Using Haiku 4.5 instead of Sonnet. The task is structured enough that Haiku does fine and costs way less. Easy to swap if results get worse.
- PDF extraction is cached with `@st.cache_data` keyed on the file bytes, so typing in the JD box doesn't re-extract the same PDF on every keystroke.
- Each layer has a try/except or fallback path. The point isn't perfection, it's that failures show a useful message instead of a Python traceback.

## Limitations

- Doesn't handle scanned PDFs (would need OCR)
- LaTeX resumes with FontAwesome icons produce some junk in the extracted text (cid:131 artifacts). Doesn't affect Claude's output but it's there.
- Costs about a cent per analysis

## Author

Kareem Deeb, Computer Engineering at McMaster. [LinkedIn](https://linkedin.com/in/abdulkareem-deeb-513009332).
