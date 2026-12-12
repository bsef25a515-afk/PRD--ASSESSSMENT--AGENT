import streamlit as st
import tempfile
from pathlib import Path
from prd_auditor import read_prd, ask_model, section

st.set_page_config(page_title="PRD Assessment Agent", page_icon="📋", layout="wide")
st.title("📋 PRD Assessment Agent")
st.write("Upload a PRD to validate product value and verify requirements using your local Llama model.")
st.info("Your PRD is processed by Ollama running locally at localhost:11434.")
uploaded = st.file_uploader("Choose a PRD file", type=["docx", "pdf", "txt", "md"])

with st.expander("What is checked?"):
    st.markdown("""
    **Validation:** product-market-fit evidence, user problem clarity, business value,
    customer/persona alignment, feature value and scope.

    **Verification:** completeness, requirement clarity, acceptance criteria,
    measurable KPIs and internal consistency.
    """)

if uploaded and st.button("Assess PRD", type="primary"):
    temp_path = None
    try:
        suffix = Path(uploaded.name).suffix
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded.getvalue())
            temp_path = Path(tmp.name)
        with st.spinner("Reading PRD and asking local Llama model... This may take a few minutes."):
            prd = read_prd(temp_path)
            answer = ask_model(prd)
        items = {
            "Audit Report": section(answer, "===START_AUDIT_REPORT===", "===END_AUDIT_REPORT==="),
            "Corrected PRD": section(answer, "===START_CORRECTED_PRD===", "===END_CORRECTED_PRD==="),
            "Stakeholder Action Plan": section(answer, "===START_STAKEHOLDER_PLAN===", "===END_STAKEHOLDER_PLAN===")
        }
        if not all(items.values()):
            st.error("The model did not return all required sections. Try a shorter PRD.")
            st.text_area("Raw model response", answer, height=350)
        else:
            st.session_state["results"] = items
            st.success("Assessment complete.")
    except Exception as e:
        st.error(f"Could not complete assessment: {e}")
        st.caption("Check that Ollama is open and `ollama pull llama3.2` has completed.")
    finally:
        if temp_path:
            temp_path.unlink(missing_ok=True)

if "results" in st.session_state:
    names = list(st.session_state["results"].keys())
    tabs = st.tabs(names)
    for tab, name in zip(tabs, names):
        with tab:
            content = st.session_state["results"][name]
            st.markdown(content)
            st.download_button("Download " + name, content,
                               file_name=name.lower().replace(" ", "_") + ".md",
                               mime="text/markdown", key=name)

st.divider()
st.caption("Prototype: AI-generated scores need human review. Market fit is assessed from PRD evidence, not independent market research.")
