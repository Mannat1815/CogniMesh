import streamlit as st
from collaborative_agents import (
    run_planning_agent,
    run_coordination_agent,
    run_execution_agent
)
from openrouter_llms import llm_configs
import os
import tempfile
import subprocess
import markdown
import re
import logging
import shutil

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(layout="wide")
st.title("CogniMesh - Collaborative agent system for complex projects")

# Initialize session state
if "planning_result" not in st.session_state:
    st.session_state.planning_result = None
if "draft_output" not in st.session_state:
    st.session_state.draft_output = None
if "prompt" not in st.session_state:
    st.session_state.prompt = ""
if "coord_response" not in st.session_state:
    st.session_state.coord_response = None
if "human_risk_input" not in st.session_state:
    st.session_state.human_risk_input = ""
if "human_progress_input" not in st.session_state:
    st.session_state.human_progress_input = ""
if "execution_result" not in st.session_state:
    st.session_state.execution_result = None
if "human_feedback" not in st.session_state:
    st.session_state.human_feedback = ""
if "execution_files" not in st.session_state:
    st.session_state.execution_files = []

st.sidebar.header("Project Setup")

with st.sidebar.form("planner_form"):
    prompt = st.text_area("Enter your project prompt")
    files = st.file_uploader("Upload files", accept_multiple_files=True)
    submitted = st.form_submit_button("Run Planning Agent")

if submitted:
    if not prompt:
        st.error("Please enter a project prompt.")
    elif not files:
        st.error("Please upload at least one file.")
    else:
        os.makedirs("temp", exist_ok=True)
        with st.spinner("Running planning agent..."):
            paths = []
            for f in files:
                file_path = f"temp/{f.name}"
                with open(file_path, "wb") as f_out:
                    f_out.write(f.read())
                paths.append(file_path)

            st.session_state.prompt = prompt
            try:
                st.session_state.planning_result = run_planning_agent(paths, prompt)
                st.session_state.coord_response = None
                st.session_state.human_risk_input = ""
                st.session_state.human_progress_input = ""
                st.session_state.execution_result = None
                st.session_state.human_feedback = ""
                st.session_state.execution_files = []
                st.success("Planning complete ✅")
            except Exception as e:
                st.error(f"Planning agent failed: {str(e)}")
                logger.error(f"Planning agent failed: {str(e)}")

# Display planning results if available
if st.session_state.planning_result:
    with st.expander("📘 Data Chomper Result"):
        st.markdown(st.session_state.planning_result.get("data_chomper_result", "No output."))
    with st.expander("🔍 Gap Finder Result"):
        st.markdown(st.session_state.planning_result.get("gap_finder_result", "No output."))
    with st.expander("🧭 Advisor Result"):
        st.markdown(st.session_state.planning_result.get("advisor_result", "No output."))
    with st.expander("🛠 Resource Allocation Plan"):
        st.markdown(st.session_state.planning_result.get("resource_allocator_result", "No output."))

    st.markdown("---")
    st.subheader("🧾 Final Planning Draft")

    with st.form("draft_form"):
        gap_clarifications = st.text_area("✍️ Fill missing gaps (from Gap Finder)")
        chosen_method = st.text_input("✅ Chosen methodology (from Advisor)")
        draft_submit = st.form_submit_button("Generate Draft Plan")

        if draft_submit:
            if not gap_clarifications or not chosen_method:
                st.error("Please provide gap clarifications and chosen methodology.")
            else:
                with st.spinner("Generating draft plan..."):
                    draft_prompt = f"""
                    Create a detailed project planning draft based on:

                    Original Prompt: {st.session_state.prompt}

                    Gap Clarifications: {gap_clarifications}

                    Chosen Methodology: {chosen_method}

                    Include:
                    - Objective
                    - Problem Statement
                    - Goals
                    - Key Deliverables
                    - Resource Allocation Summary
                    - Methodology
                    - Timeline Overview
                    - KPIs

                    Format it in markdown.
                    """
                    try:
                        st.session_state.draft_output = llm_configs["draft"].predict(draft_prompt)
                        if not st.session_state.draft_output.strip():
                            st.session_state.draft_output = "⚠️ Error: Empty response from model."
                            st.error("Empty response from draft model")
                        else:
                            st.session_state.coord_response = None
                            st.session_state.human_risk_input = ""
                            st.session_state.human_progress_input = ""
                            st.session_state.execution_result = None
                            st.session_state.human_feedback = ""
                            st.session_state.execution_files = []
                            st.success("Draft generated ✅")
                    except Exception as e:
                        error_msg = f"Failed to generate draft: {str(e)}"
                        st.session_state.draft_output = error_msg
                        st.error(error_msg)
                        logger.error(error_msg)

    # Display draft output and provide PDF download
    if st.session_state.draft_output:
        st.success("Draft ready ✅")
        st.markdown(st.session_state.draft_output)

        # Markdown download
        st.download_button(
            "⬇️ Download Draft as Markdown",
            st.session_state.draft_output,
            file_name="planning_draft.md"
        )

        # Check for latexmk availability
        latex_available = shutil.which("latexmk") is not None
        if not latex_available:
            st.warning("LaTeX (latexmk) not found. Install MiKTeX or TeX Live and ensure latexmk is in PATH.")
        else:
            try:
                # Escape LaTeX special characters
                latex_content = markdown.markdown(st.session_state.draft_output)
                latex_content = latex_content.replace("<h1>", "\\section{").replace("</h1>", "}").replace("<h2>", "\\subsection{").replace("</h2>", "}").replace("<ul>", "\\begin{itemize}").replace("</ul>", "\\end{itemize}").replace("<li>", "\\item ").replace("</li>", "").replace("<p>", "").replace("</p>", "\n")
                latex_content = re.sub(r'([_%&#${}^~\\])', r'\\\1', latex_content)

                # LaTeX document with Unicode support
                latex_doc = f"""
\\documentclass[a4paper,12pt]{{article}}
\\usepackage{{fontspec}}
\\usepackage[utf8]{{inputenc}}
\\usepackage{{ucharclasses}}
\\usepackage{{geometry}}
\\geometry{{margin=1in}}
\\usepackage{{enumitem}}
\\usepackage{{hyperref}}
\\usepackage{{parskip}}
\\usepackage{{textcomp}}
\\usepackage{{titlesec}}
\\titleformat{{\\section}}[block]{{\\Large\\bfseries}}{{}}{{0pt}}{{}}
\\titleformat{{\\subsection}}[block]{{\\large\\bfseries}}{{}}{{0pt}}{{}}
\\begin{{document}}
\\title{{Project Planning Draft}}
\\maketitle
{latex_content}
\\end{{document}}
"""

                # Write LaTeX to temporary file
                with tempfile.NamedTemporaryFile(mode='w', suffix='.tex', delete=False, encoding='utf-8') as tex_file:
                    tex_file.write(latex_doc)
                    tex_file_path = tex_file.name

                # Try lualatex, fallback to pdflatex
                pdf_path = tex_file_path.replace('.tex', '.pdf')
                try:
                    result = subprocess.run(['latexmk', '-pdf', '-lualatex', tex_file_path], check=True, capture_output=True, text=True)
                    logger.info(f"latexmk (lualatex) output: {result.stdout}")
                except subprocess.CalledProcessError as e:
                    logger.warning(f"lualatex failed: {e.stderr}. Trying pdflatex...")
                    result = subprocess.run(['latexmk', '-pdf', '-pdflatex', tex_file_path], check=True, capture_output=True, text=True)
                    logger.info(f"latexmk (pdflatex) output: {result.stdout}")

                # Read PDF and offer for download
                with open(pdf_path, 'rb') as pdf_file:
                    st.download_button(
                        "⬇️ Download Draft as PDF",
                        pdf_file.read(),
                        file_name="planning_draft.pdf",
                        mime="application/pdf"
                    )

                # Clean up temporary files
                for ext in ['.tex', '.aux', '.log', '.out', '.pdf', '.fls', '.fdb_latexmk']:
                    try:
                        os.remove(tex_file_path.replace('.tex', ext))
                    except OSError:
                        pass

            except subprocess.CalledProcessError as e:
                error_msg = f"Failed to generate PDF: {str(e)}\nlatexmk stderr: {e.stderr}"
                st.error(error_msg)
                logger.error(error_msg)
            except Exception as e:
                error_msg = f"Failed to generate PDF: {str(e)}"
                st.error(error_msg)
                logger.error(error_msg)

st.markdown("---")
st.subheader("📅 Coordination Agent")

# Check if draft exists and set default prompt
if st.session_state.draft_output and not st.session_state.coord_response:
    st.info("I've imported your approved project plan. Ready to build a detailed timeline? (Reply 'Yes' to proceed or 'Modify plan' to adjust.)")
    coord_response = st.selectbox("Select response:", ["", "Yes", "Modify plan"], key="coord_response_select")
    if coord_response:
        st.session_state.coord_response = coord_response

if st.session_state.coord_response == "Modify plan":
    st.warning("Please modify the plan in the 'Final Planning Draft' section above and regenerate the draft.")
elif st.session_state.coord_response == "Yes":
    coord_prompt = st.session_state.draft_output or ""
    if not coord_prompt:
        st.error("No draft available to proceed. Please generate a draft first.")
    else:
        with st.form("coord_input_form"):
            human_risk_input = st.text_area("Provide risk feedback (issues, risks, or unplanned events):", value=st.session_state.human_risk_input)
            human_progress_input = st.text_area("Provide progress updates (current status, KPI metrics):", value=st.session_state.human_progress_input)
            coord_submit = st.form_submit_button("Run Coordination Agent")

            if coord_submit:
                st.session_state.human_risk_input = human_risk_input
                st.session_state.human_progress_input = human_progress_input
                with st.spinner("Running coordination agent..."):
                    try:
                        result = run_coordination_agent(
                            prompt=coord_prompt,
                            human_risk_input=human_risk_input,
                            human_progress_input=human_progress_input
                        )
                        st.session_state.coord_response = result
                        st.success("Coordination complete ✅")

                        with st.expander("📆 Timeline"):
                            st.markdown(result.get("timeline", "No timeline generated."))
                        with st.expander("📅 Meetings"):
                            st.markdown(result.get("meetings", "No schedule generated."))
                        with st.expander("🔔 Pings"):
                            st.markdown(result.get("pings", "No notifications defined."))
                        with st.expander("⚠ Risk Feedback"):
                            st.markdown(result.get("risk_report", "No risk feedback."))
                        with st.expander("📈 Tracker"):
                            st.markdown(result.get("progress", "No progress reported."))
                    except Exception as e:
                        error_msg = f"Failed to run coordination agent: {str(e)}"
                        st.error(error_msg)
                        logger.error(error_msg)
else:
    coord_prompt = st.text_area("Describe the plan/timeline inputs")
    with st.form("coord_input_form"):
        human_risk_input = st.text_area("Provide risk feedback (issues, risks, or unplanned events):", value=st.session_state.human_risk_input)
        human_progress_input = st.text_area("Provide progress updates (current status, KPI metrics):", value=st.session_state.human_progress_input)
        coord_submit = st.form_submit_button("Run Coordination Agent")

        if coord_submit:
            if not coord_prompt:
                st.error("Please enter coordination input.")
            else:
                st.session_state.human_risk_input = human_risk_input
                st.session_state.human_progress_input = human_progress_input
                with st.spinner("Running coordination agent..."):
                    try:
                        result = run_coordination_agent(
                            prompt=coord_prompt,
                            human_risk_input=human_risk_input,
                            human_progress_input=human_progress_input
                        )
                        st.session_state.coord_response = result
                        st.success("Coordination complete ✅")

                        with st.expander("📆 Timeline"):
                            st.markdown(result.get("timeline", "No timeline generated."))
                        with st.expander("📅 Meetings"):
                            st.markdown(result.get("meetings", "No schedule generated."))
                        with st.expander("🔔 Pings"):
                            st.markdown(result.get("pings", "No notifications defined."))
                        with st.expander("⚠ Risk Feedback"):
                            st.markdown(result.get("risk_report", "No risk feedback."))
                        with st.expander("📈 Tracker"):
                            st.markdown(result.get("progress", "No progress reported."))
                    except Exception as e:
                        error_msg = f"Failed to run coordination agent: {str(e)}"
                        st.error(error_msg)
                        logger.error(error_msg)

st.markdown("---")
st.subheader("🛠 Execution Agent")

with st.form("execution_form"):
    exec_prompt = st.text_area("Enter execution prompt (e.g., 'Test backend code' or 'Evaluate UI design')", value=st.session_state.draft_output or "")
    exec_files = st.file_uploader("Upload code or design files for testing/evaluation/documentation", accept_multiple_files=True, key="exec_file_uploader")
    human_feedback = st.text_area("Provide feedback (e.g., small changes or issues for retesting):", value=st.session_state.human_feedback)
    exec_submit = st.form_submit_button("Run Execution Agent")

    if exec_submit:
        if not exec_prompt:
            st.error("Please enter an execution prompt.")
        else:
            os.makedirs("temp", exist_ok=True)
            files_content = []
            if exec_files:
                st.session_state.execution_files = []
                for f in exec_files:
                    file_path = f"temp/{f.name}"
                    with open(file_path, "wb") as f_out:
                        f_out.write(f.read())
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f_in:
                        files_content.append(f"File: {f.name}\nContent:\n{f_in.read()}\n")
                    st.session_state.execution_files.append(file_path)

            files_content_str = "\n".join(files_content) if files_content else "No files provided."
            st.session_state.human_feedback = human_feedback
            with st.spinner("Running execution agent..."):
                try:
                    st.session_state.execution_result = run_execution_agent(
                        prompt=exec_prompt,
                        files_content=files_content_str,
                        human_feedback=human_feedback
                    )
                    st.success("Execution complete ✅")
                except Exception as e:
                    error_msg = f"Failed to run execution agent: {str(e)}"
                    st.error(error_msg)
                    logger.error(error_msg)

# Display execution results if available
if st.session_state.execution_result:
    with st.expander("🧪 Test Report"):
        st.markdown(st.session_state.execution_result.get("test_report", "No test output."))
    with st.expander("📝 Feedback"):
        st.markdown(st.session_state.execution_result.get("feedback_notes", "No feedback logged."))
    with st.expander("🧠 Evaluation"):
        st.markdown(st.session_state.execution_result.get("eval_report", "No eval output."))
    with st.expander("📘 Docs"):
        st.markdown(st.session_state.execution_result.get("doc_output", "No documentation generated."))