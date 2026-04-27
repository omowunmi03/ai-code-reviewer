import streamlit as st
import json
import os
from groq import Groq

# =========================
# 🔑 API KEY (DO NOT HARDCODE IN PRODUCTION)
# =========================
API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(api_key=API_KEY)
MODEL = "llama-3.3-70b-versatile"

# =========================
# MEMORY
# =========================
if "history" not in st.session_state:
    st.session_state.history = []

# =========================
# SYSTEM PROMPT (UPGRADED)
# =========================
SYSTEM_CONTEXT = """
You are a senior software engineer and strict PR code reviewer.

You analyze code and MUST return practical, executable fixes.

CRITICAL RULES:
- Do NOT hallucinate issues
- Only report real, visible bugs
- Every issue MUST have a concrete fix
- Fix must be valid code replacement
- Be precise and developer-focused

OUTPUT FORMAT RULES:
Return ONLY valid JSON.

Each issue must include:
- line_number (estimate if needed)
- type
- severity (High, Medium, Low)
- description
- fix (exact corrected code snippet)

ALSO include:
- fixed_code (FULL corrected version of the code)

NO extra commentary outside JSON.
"""

# =========================
# PROMPT BUILDER
# =========================
def build_prompt(code, language, stage):
    memory = "\n".join(st.session_state.history[-5:])

    stage_text = (
        "Stage 1: Full code review"
        if stage == 1
        else "Stage 2: PR / diff review"
    )

    return f"""
{SYSTEM_CONTEXT}

{stage_text}

Language: {language}

Recent Memory:
{memory}

CODE:
{code}

Return JSON in this format:

{{
  "summary": "",
  "confidence": 0.0,
  "issues": [
    {{
      "line_number": 0,
      "type": "",
      "severity": "High | Medium | Low",
      "description": "",
      "fix": ""
    }}
  ],
  "fixed_code": "",
  "improvements": []
}}
"""

# =========================
# GROQ CALL
# =========================
def call_groq(prompt):
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content

    except Exception as e:
        return json.dumps({
            "summary": "AI service unavailable",
            "confidence": 0.0,
            "issues": [],
            "improvements": [str(e)],
            "fixed_code": ""
        })

# =========================
# REVIEW ENGINE
# =========================
def review_code(code, language, stage):
    prompt = build_prompt(code, language, stage)
    return call_groq(prompt)

# =========================
# SAFE JSON PARSER
# =========================
def parse_json(text):
    try:
        start = text.find("{")
        end = text.rfind("}") + 1
        return json.loads(text[start:end])
    except:
        return None

# =========================
# UI
# =========================
st.set_page_config(page_title="AI Code Reviewer (Groq)", layout="wide")

st.title("🧠 AI Code Reviewer Pro (Groq Edition)")
st.write("Bug detection + PR fixes + full corrected code output")

language = st.selectbox("Language", ["Python", "JavaScript", "C++", "Java", "Other"])

mode = st.radio("Mode", ["Stage 1 (Full Review)", "Stage 2 (Diff Review)", "Both"])

code_input = st.text_area("Paste Code Here", height=250)

diff_input = ""
if mode in ["Stage 2 (Diff Review)", "Both"]:
    diff_input = st.text_area("Paste Diff / PR Code", height=200)

# =========================
# RUN REVIEW
# =========================
if st.button("Run Review"):

    if not code_input.strip():
        st.warning("Please enter code")

    else:

        # -------- STAGE 1 --------
        if mode in ["Stage 1 (Full Review)", "Both"]:

            with st.spinner("Analyzing code..."):
                result = review_code(code_input, language, 1)
                parsed = parse_json(result)

            st.subheader("🔍 Stage 1 Result")

            if parsed:
                st.success(parsed.get("summary", ""))
                st.write("Confidence:", parsed.get("confidence", 0))

                for issue in parsed.get("issues", []):
                    st.error(
                        f"Line {issue.get('line_number')} | "
                        f"{issue.get('severity')} | {issue.get('type')}"
                    )
                    st.write(issue.get("description"))
                    st.code(issue.get("fix"))

                st.subheader("🛠️ Fixed Code")
                st.code(parsed.get("fixed_code", ""))

                st.session_state.history.append(code_input)

            else:
                st.code(result)

        # -------- STAGE 2 --------
        if mode in ["Stage 2 (Diff Review)", "Both"] and diff_input.strip():

            with st.spinner("Analyzing diff..."):
                result = review_code(diff_input, language, 2)
                parsed = parse_json(result)

            st.subheader("🧬 Stage 2 Result")

            if parsed:
                st.success(parsed.get("summary", ""))
                st.write("Confidence:", parsed.get("confidence", 0))

                for issue in parsed.get("issues", []):
                    st.error(
                        f"Line {issue.get('line_number')} | "
                        f"{issue.get('severity')} | {issue.get('type')}"
                    )
                    st.write(issue.get("description"))
                    st.code(issue.get("fix"))

                st.subheader("🛠️ Fixed Code")
                st.code(parsed.get("fixed_code", ""))

            else:
                st.code(result)

# =========================
# FOOTER
# =========================
st.info("Groq + Line-Level Debugging + Auto Fix Generation + PR Simulation")