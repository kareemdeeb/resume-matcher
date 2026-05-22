import os
import json
import re
import streamlit as st
import pdfplumber
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

st.set_page_config(
    page_title="Resume Matcher",
    page_icon="📄",
    layout="wide"
)

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

st.title("📄 Resume Matcher")
st.write("Upload your resume and paste a job description to see how well they match. Powered by Claude.")

with st.expander("How it works"):
    st.markdown("""
    1. Upload your resume as a PDF
    2. Paste the job description you're targeting
    3. Click **Analyze** — Claude reads both and returns:
        - A match score from 0 to 100
        - Specific keywords missing from your resume
        - Skills and experiences that already align well
        - Section-by-section rewrite suggestions
    
    Your resume and the job description are sent to the Anthropic API for analysis. They are not stored anywhere.
    """)

col_left, col_right = st.columns(2)

with col_left:
    uploaded_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])

with col_right:
    job_description = st.text_area("Paste the job description here", height=250)

@st.cache_data(show_spinner=False)
def extract_text_from_pdf(pdf_bytes):
    text = ""
    import io
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def build_prompt(resume_text, job_description):
    return f"""You are an expert technical recruiter and resume reviewer with deep experience evaluating engineering candidates against job requirements.

Your task is to analyze how well the following resume matches the given job description. Be honest and rigorous — do not inflate the score.

Return your analysis as a single JSON object with this exact structure:

{{
  "score": <integer 0-100 representing overall match quality>,
  "missing_keywords": [<list of important skills, tools, or qualifications from the job description that are absent or weak in the resume>],
  "strong_matches": [<list of skills, tools, or experiences from the resume that strongly align with the job description>],
  "rewrite_suggestions": [
    {{
      "section": "<section name, e.g. Projects, Experience, Skills>",
      "current_issue": "<what's weak or missing in this section relative to the job>",
      "suggestion": "<specific concrete rewrite suggestion>"
    }}
  ]
}}

Rules:
- Return ONLY the JSON object. No markdown code fences, no preamble, no explanation.
- The score should reflect a realistic recruiter assessment, not a participation grade.
- missing_keywords should be specific technical terms, not vague qualities.
- strong_matches should reference actual evidence from the resume.
- Provide 2-5 rewrite_suggestions, focused on the highest-impact changes.

---

RESUME:
{resume_text}

---

JOB DESCRIPTION:
{job_description}
"""

def analyze_resume(resume_text, job_description):
    prompt = build_prompt(resume_text, job_description)
    
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=2000,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    return message.content[0].text

def parse_claude_response(raw_response):
    cleaned = raw_response.strip()
    
    fence_pattern = r"^```(?:json)?\s*(.*?)\s*```$"
    match = re.match(fence_pattern, cleaned, re.DOTALL)
    if match:
        cleaned = match.group(1).strip()
    
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        return {"error": str(e), "raw": raw_response}

def render_results(result):
    score = result.get("score", 0)
    
    st.subheader("Match Score")
    
    if score >= 80:
        score_color = "#22c55e"
    elif score >= 60:
        score_color = "#f59e0b"
    else:
        score_color = "#ef4444"
    
    st.markdown(f"<h1 style='color: {score_color}; margin-bottom: 0;'>{score}/100</h1>", unsafe_allow_html=True)
    st.progress(score / 100)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Strong Matches")
        matches = result.get("strong_matches", [])
        if matches:
            for match in matches:
                st.markdown(f"- ✅ {match}")
        else:
            st.markdown("_No strong matches identified._")
    
    with col2:
        st.subheader("Missing Keywords")
        missing = result.get("missing_keywords", [])
        if missing:
            for keyword in missing:
                st.markdown(f"- ❌ {keyword}")
        else:
            st.markdown("_No critical gaps identified._")
    
    st.subheader("Rewrite Suggestions")
    suggestions = result.get("rewrite_suggestions", [])
    if suggestions:
        for i, suggestion in enumerate(suggestions, start=1):
            with st.expander(f"{i}. {suggestion.get('section', 'Section')}"):
                st.markdown(f"**Issue:** {suggestion.get('current_issue', '')}")
                st.markdown(f"**Suggestion:** {suggestion.get('suggestion', '')}")
    else:
        st.markdown("_No specific rewrite suggestions._")

resume_text = None
if uploaded_file is not None:
    pdf_bytes = uploaded_file.read()
    resume_text = extract_text_from_pdf(pdf_bytes)
    
    with st.expander("Preview extracted resume text"):
        st.text(resume_text)

st.markdown("---")

analyze_disabled = not (uploaded_file is not None and job_description and len(job_description.strip()) > 50)

if analyze_disabled:
    missing_items = []
    if uploaded_file is None:
        missing_items.append("upload a resume")
    if not job_description or len(job_description.strip()) <= 50:
        missing_items.append("paste a job description (at least 50 characters)")
    st.info(f"To analyze, please: {' and '.join(missing_items)}.")

if st.button("Analyze", disabled=analyze_disabled, type="primary"):
    try:
        with st.spinner("Claude is analyzing your resume..."):
            raw_response = analyze_resume(resume_text, job_description)
            result = parse_claude_response(raw_response)
        
        if "error" in result:
            st.error(f"Could not parse Claude's response as JSON: {result['error']}")
            with st.expander("Raw response (for debugging)"):
                st.code(result["raw"])
        else:
            render_results(result)
    except Exception as e:
        st.error(f"Something went wrong while contacting Claude: {e}")
        st.markdown("Common causes: missing API key in `.env`, API credit exhausted, or network issue.")
