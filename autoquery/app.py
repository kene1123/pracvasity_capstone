import streamlit as st
import google.generativeai as genai
import json

st.set_page_config(
    page_title="AutoQuery — AI Research Summarizer",
    page_icon="🔍",
    layout="centered"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500&family=DM+Serif+Display&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.hero-title {
    font-family: 'DM Serif Display', serif;
    font-size: 2.4rem;
    font-weight: 400;
    line-height: 1.2;
    margin-bottom: 0.5rem;
}
.hero-sub {
    color: #888;
    font-size: 1rem;
    margin-bottom: 2rem;
    line-height: 1.7;
}
.badge {
    display: inline-block;
    font-size: 11px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    background: rgba(200,240,100,0.12);
    color: #C8F064;
    border: 0.5px solid rgba(200,240,100,0.3);
    padding: 3px 10px;
    border-radius: 99px;
    margin-bottom: 1rem;
}
.section-label {
    font-size: 10px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #555;
    margin-bottom: 6px;
    margin-top: 1rem;
}
.insight-item {
    font-size: 14px;
    color: #e0e0e0;
    padding: 6px 0;
    border-bottom: 0.5px solid #1e1e1e;
    line-height: 1.65;
}
.tip-box {
    background: rgba(200,240,100,0.07);
    border: 0.5px solid rgba(200,240,100,0.2);
    border-radius: 8px;
    padding: 12px 16px;
    font-size: 14px;
    color: #e0e0e0;
    line-height: 1.7;
    margin-top: 0.5rem;
}
.divider { height: 0.5px; background: #1e1e1e; margin: 1rem 0; }
.about-card {
    background: #13161A;
    border: 0.5px solid #1e1e1e;
    border-radius: 10px;
    padding: 12px 16px;
    margin-bottom: 8px;
}
.about-card-label { font-size: 11px; color: #444; margin-bottom: 4px; }
.about-card-val { font-size: 14px; color: #e0e0e0; font-weight: 500; }
</style>
""", unsafe_allow_html=True)

genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])

st.markdown('<div class="badge">AutoQuery</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">AI research summarizer</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">Enter any academic topic. Get a structured summary with key insights, definitions, and open questions — instantly.</div>', unsafe_allow_html=True)

topic = st.text_area(
    "Research topic or question",
    placeholder="e.g. The role of dopamine in motivation and reward, or How does CRISPR-Cas9 work?",
    height=100
)

col1, col2, col3 = st.columns([2, 2, 1])
with col1:
    depth = st.selectbox("Level", ["Undergraduate", "Postgraduate", "Research / expert"], index=1)
with col2:
    field = st.selectbox("Field", ["Any field", "STEM", "Social sciences", "Humanities", "Medicine / health", "Computer science"])
with col3:
    st.markdown("<br>", unsafe_allow_html=True)
    run = st.button("Summarize →", use_container_width=True, type="primary")

if run:
    if not topic.strip():
        st.warning("Please enter a research topic first.")
    else:
        depth_label = depth.lower()
        field_label = "" if field == "Any field" else f" in the field of {field.lower()}"

        prompt = f"""You are AutoQuery, an academic research summarizer. A student has submitted a research topic.

Topic: "{topic}"
Level: {depth_label}{field_label}

Respond ONLY with a valid JSON object. No markdown, no backticks, no preamble. Exactly these keys:
{{
  "definition": "A clear 2-3 sentence definition or overview of the topic",
  "key_insights": ["insight 1", "insight 2", "insight 3", "insight 4"],
  "key_concepts": ["concept 1", "concept 2", "concept 3"],
  "open_questions": ["question 1", "question 2"],
  "study_tip": "One concrete actionable study or research tip for this topic"
}}"""

        with st.spinner("Generating summary…"):
            try:
                model = genai.GenerativeModel("gemini-1.5-flash")
                response = model.generate_content(prompt)
                raw = response.text
                clean = raw.replace("```json", "").replace("```", "").strip()
                data = json.loads(clean)

                st.divider()

                st.markdown('<div class="section-label">Overview</div>', unsafe_allow_html=True)
                st.markdown(f"<p style='font-size:15px;line-height:1.75;color:#e0e0e0'>{data['definition']}</p>", unsafe_allow_html=True)

                st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
                st.markdown('<div class="section-label">Key insights</div>', unsafe_allow_html=True)
                for insight in data["key_insights"]:
                    st.markdown(f'<div class="insight-item">— {insight}</div>', unsafe_allow_html=True)

                st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
                st.markdown('<div class="section-label">Core concepts to know</div>', unsafe_allow_html=True)
                for concept in data["key_concepts"]:
                    st.markdown(f'<div class="insight-item">— {concept}</div>', unsafe_allow_html=True)

                st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
                st.markdown('<div class="section-label">Open research questions</div>', unsafe_allow_html=True)
                for question in data["open_questions"]:
                    st.markdown(f'<div class="insight-item">— {question}</div>', unsafe_allow_html=True)

                st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
                st.markdown('<div class="section-label">Study tip</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="tip-box">{data["study_tip"]}</div>', unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)
                summary_text = f"""AutoQuery Summary: {topic}

OVERVIEW
{data['definition']}

KEY INSIGHTS
""" + "\n".join(f"— {i}" for i in data["key_insights"]) + f"""

CORE CONCEPTS
""" + "\n".join(f"— {c}" for c in data["key_concepts"]) + f"""

OPEN QUESTIONS
""" + "\n".join(f"— {q}" for q in data["open_questions"]) + f"""

STUDY TIP
{data['study_tip']}"""

                st.download_button(
                    "Download summary as .txt",
                    data=summary_text,
                    file_name="autoquery_summary.txt",
                    mime="text/plain"
                )

            except json.JSONDecodeError:
                st.error("Could not parse the AI response. Please try again.")
            except Exception as e:
                st.error(f"Something went wrong: {str(e)}")

st.markdown("---")

st.markdown('<div class="section-label">About the developer</div>', unsafe_allow_html=True)
st.markdown("<p style='font-size:15px;color:#888;line-height:1.75;margin-bottom:1rem'>Systems engineer and automation data analyst based in Enugu, Nigeria. Working across data engineering, machine learning, and full-stack web development — building production-ready tools with free-tier infrastructure.</p>", unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    st.markdown('<div class="about-card"><div class="about-card-label">Previous project</div><div class="about-card-val">Ke-Netflix</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="about-card"><div class="about-card-label">Stack</div><div class="about-card-val">Python · NLP · APIs</div></div>', unsafe_allow_html=True)
with col2:
    st.markdown('<div class="about-card"><div class="about-card-label">Previous project</div><div class="about-card-val">FanHub 2026</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="about-card"><div class="about-card-label">Powered by</div><div class="about-card-val">Gemini (Google)</div></div>', unsafe_allow_html=True)

st.markdown(
    "<p style='text-align:center;font-size:12px;color:#444;margin-top:1.5rem'>Built with ElevenLabs · Leonardo.ai · Gamma.app · AutoQuery by Kene</p>",
    unsafe_allow_html=True
)
