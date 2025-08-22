# collaborative_agents.py
import os
from typing import Dict
from langgraph.graph import StateGraph, END
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain_community.embeddings import HuggingFaceBgeEmbeddings
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from openrouter_llms import llm_configs
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# === Planning Agent Nodes ===
def data_chomper_node(state: Dict) -> Dict:
    try:
        files = state.get("files", [])
        loaded_docs = []
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext == ".pdf":
                loader = PyPDFLoader(file)
            elif ext == ".docx":
                loader = Docx2txtLoader(file)
            elif ext == ".txt":
                loader = TextLoader(file)
            else:
                logger.warning(f"Unsupported file extension: {ext}")
                continue
            loaded_docs.extend(loader.load())

        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.split_documents(loaded_docs)
        embedding_model = HuggingFaceBgeEmbeddings(model_name="BAAI/bge-small-en")
        vectorstore = FAISS.from_documents(chunks, embedding=embedding_model)

        state["docs"] = chunks
        state["vectorstore"] = vectorstore
        state["data_chomper_result"] = f"Indexed {len(chunks)} chunks."
        logger.info(f"data_chomper_node: Indexed {len(chunks)} chunks")
    except Exception as e:
        state["data_chomper_result"] = f"Error in data_chomper_node: {str(e)}"
        logger.error(f"data_chomper_node failed: {str(e)}")
    return state

def gap_finder_node(state: Dict) -> Dict:
    try:
        llm = llm_configs["gap_finder"]
        prompt = state.get("prompt", "")
        query = f"You're a gap analyst. List gaps in this project:\n{prompt}\nRespond in bullet points."
        state["gap_finder_result"] = llm.predict(query)
        logger.info("gap_finder_node: Successfully generated gap analysis")
    except Exception as e:
        state["gap_finder_result"] = f"Error in gap_finder_node: {str(e)}"
        logger.error(f"gap_finder_node failed: {str(e)}")
    return state

def advisor_node(state: Dict) -> Dict:
    try:
        llm = llm_configs["advisor"]
        template = PromptTemplate.from_template("Given the project: {prompt}\nList 2 methodologies with pros/cons.")
        chain = LLMChain(llm=llm, prompt=template)
        state["advisor_result"] = chain.run(prompt=state.get("prompt", ""))
        logger.info("advisor_node: Successfully generated methodology recommendations")
    except Exception as e:
        state["advisor_result"] = f"Error in advisor_node: {str(e)}"
        logger.error(f"advisor_node failed: {str(e)}")
    return state

def resource_allocator_node(state: Dict) -> Dict:
    try:
        llm = llm_configs["resource_allocator"]
        template = PromptTemplate.from_template("Draft team, infra, timeline & KPIs based on: {prompt}")
        chain = LLMChain(llm=llm, prompt=template)
        state["resource_allocator_result"] = chain.run(prompt=state.get("prompt", ""))
        logger.info("resource_allocator_node: Successfully generated resource allocation")
    except Exception as e:
        state["resource_allocator_result"] = f"Error in resource_allocator_node: {str(e)}"
        logger.error(f"resource_allocator_node failed: {str(e)}")
    return state

def build_planning_graph():
    builder = StateGraph(dict)
    builder.add_node("data_chomper", data_chomper_node)
    builder.add_node("gap_finder", gap_finder_node)
    builder.add_node("advisor", advisor_node)
    builder.add_node("resource_allocator", resource_allocator_node)
    builder.set_entry_point("data_chomper")
    builder.add_edge("data_chomper", "gap_finder")
    builder.add_edge("gap_finder", "advisor")
    builder.add_edge("advisor", "resource_allocator")
    builder.add_edge("resource_allocator", END)
    return builder.compile()

def run_planning_agent(files: list[str], prompt: str) -> Dict:
    try:
        result = build_planning_graph().invoke({"files": files, "prompt": prompt})
        logger.info("run_planning_agent: Successfully completed planning")
        return result
    except Exception as e:
        logger.error(f"run_planning_agent failed: {str(e)}")
        return {"error": f"Planning agent failed: {str(e)}"}

# === Coordination Agent Nodes ===
def timeline_creator_node(state: Dict) -> Dict:
    try:
        llm = llm_configs["timeline"]
        prompt = state.get("prompt", "")
        template = PromptTemplate.from_template(
            """
            Generate a sprint-based timeline for the project based on the following plan:
            {prompt}
            Include:
            - Sprint breakdown (e.g., Sprint 1, Sprint 2, etc.)
            - Key milestones and deliverables
            - Estimated durations (in weeks)
            Format in markdown with clear sections.
            """
        )
        chain = LLMChain(llm=llm, prompt=template)
        state["timeline"] = chain.run(prompt=prompt)
        logger.info("timeline_creator_node: Successfully generated timeline")
    except Exception as e:
        state["timeline"] = f"Error in timeline_creator_node: {str(e)}"
        logger.error(f"timeline_creator_node failed: {str(e)}")
    return state

def meeting_scheduler_node(state: Dict) -> Dict:
    try:
        llm = llm_configs["scheduler"]
        prompt = state.get("prompt", "")
        timeline = state.get("timeline", "")
        template = PromptTemplate.from_template(
            """
            Based on the project plan:
            {prompt}
            And the timeline:
            {timeline}
            Schedule meetings for the team, individuals, and stakeholders. Include:
            - Meeting types (e.g., kickoff, sprint planning, stakeholder review)
            - Frequency (e.g., weekly, bi-weekly)
            - Attendees (e.g., team, manager, stakeholders)
            - Purpose of each meeting
            Format in markdown.
            """
        )
        chain = LLMChain(llm=llm, prompt=template)
        state["meetings"] = chain.run(prompt=prompt, timeline=timeline)
        logger.info("meeting_scheduler_node: Successfully generated meeting schedule")
    except Exception as e:
        state["meetings"] = f"Error in meeting_scheduler_node: {str(e)}"
        logger.error(f"meeting_scheduler_node failed: {str(e)}")
    return state

def pinger_node(state: Dict) -> Dict:
    try:
        llm = llm_configs["pinger"]
        prompt = state.get("prompt", "")
        timeline = state.get("timeline", "")
        template = PromptTemplate.from_template(
            """
            Based on the project plan:
            {prompt}
            And the timeline:
            {timeline}
            Define notification rules for the team, manager, and stakeholders. Include:
            - Types of notifications (e.g., push notifications, emails)
            - Triggers (e.g., before milestones, weekly updates)
            - Recipients
            Format in markdown.
            """
        )
        chain = LLMChain(llm=llm, prompt=template)
        state["pings"] = chain.run(prompt=prompt, timeline=timeline)
        logger.info("pinger_node: Successfully generated notification rules")
    except Exception as e:
        state["pings"] = f"Error in pinger_node: {str(e)}"
        logger.error(f"pinger_node failed: {str(e)}")
    return state

def risk_feedback_node(state: Dict) -> Dict:
    try:
        llm = llm_configs["risk"]
        prompt = state.get("prompt", "")
        human_risk_input = state.get("human_risk_input", "No human input provided.")
        template = PromptTemplate.from_template(
            """
            You are a manager collecting risk feedback. Based on the project plan:
            {prompt}
            And human input about issues, risks, or unplanned events:
            {human_risk_input}
            Summarize the risks and issues, including:
            - Identified risks
            - Potential impact
            - Mitigation suggestions
            Format in markdown.
            """
        )
        chain = LLMChain(llm=llm, prompt=template)
        state["risk_report"] = chain.run(prompt=prompt, human_risk_input=human_risk_input)
        logger.info("risk_feedback_node: Successfully generated risk report")
    except Exception as e:
        state["risk_report"] = f"Error in risk_feedback_node: {str(e)}"
        logger.error(f"risk_feedback_node failed: {str(e)}")
    return state

def tracker_node(state: Dict) -> Dict:
    try:
        llm = llm_configs["tracker"]
        prompt = state.get("prompt", "")
        timeline = state.get("timeline", "")
        human_progress_input = state.get("human_progress_input", "No human input provided.")
        template = PromptTemplate.from_template(
            """
            Track the project’s progress based on:
            Project Plan: {prompt}
            Timeline: {timeline}
            Human input on progress: {human_progress_input}
            Include:
            - Current progress percentage
            - Status of deliverables
            - KPI metrics (aligned with the project plan)
            - Deviations from the timeline
            Format in markdown.
            """
        )
        chain = LLMChain(llm=llm, prompt=template)
        state["progress"] = chain.run(prompt=prompt, timeline=timeline, human_progress_input=human_progress_input)
        logger.info("tracker_node: Successfully generated progress report")
    except Exception as e:
        state["progress"] = f"Error in tracker_node: {str(e)}"
        logger.error(f"tracker_node failed: {str(e)}")
    return state

def build_coordination_graph():
    builder = StateGraph(dict)
    builder.add_node("timeline", timeline_creator_node)
    builder.add_node("scheduler", meeting_scheduler_node)
    builder.add_node("pinger", pinger_node)
    builder.add_node("risk", risk_feedback_node)
    builder.add_node("tracker", tracker_node)
    builder.set_entry_point("timeline")
    builder.add_edge("timeline", "scheduler")
    builder.add_edge("scheduler", "pinger")
    builder.add_edge("pinger", "risk")
    builder.add_edge("risk", "tracker")
    builder.add_edge("tracker", END)
    return builder.compile()

def run_coordination_agent(prompt: str, human_risk_input: str = "", human_progress_input: str = "") -> Dict:
    try:
        result = build_coordination_graph().invoke({
            "prompt": prompt,
            "human_risk_input": human_risk_input,
            "human_progress_input": human_progress_input
        })
        logger.info("run_coordination_agent: Successfully completed coordination")
        return result
    except Exception as e:
        logger.error(f"run_coordination_agent failed: {str(e)}")
        return {"error": f"Coordination agent failed: {str(e)}"}

def test_node(state: Dict) -> Dict:
    try:
        llm = llm_configs["test"]
        prompt = state.get("prompt", "")
        files_content = state.get("files_content", "No files provided.")
        template = PromptTemplate.from_template(
            """
            Test the provided code or design files based on pre-decided tests:
            Project Plan: {prompt}
            Files Content: {files_content}
            Provide:
            - Test results (pass/fail)
            - Feedback on issues found
            - Potential risks
            - Unnoticed blockers
            Format in markdown.
            """
        )
        chain = LLMChain(llm=llm, prompt=template)
        state["test_report"] = chain.run(prompt=prompt, files_content=files_content)
        logger.info("test_node: Successfully generated test report")
    except Exception as e:
        state["test_report"] = f"Error in test_node: {str(e)}"
        logger.error(f"test_node failed: {str(e)}")
    return state

def feedback_node(state: Dict) -> Dict:
    try:
        llm = llm_configs["feedback"]
        prompt = state.get("prompt", "")
        test_report = state.get("test_report", "")
        human_feedback = state.get("human_feedback", "No human feedback provided.")
        template = PromptTemplate.from_template(
            """
            Collect and summarize feedback for the project:
            Project Plan: {prompt}
            Test Report: {test_report}
            Human Feedback: {human_feedback}
            Summarize:
            - Small changes requested
            - Files for retesting (if any)
            - Action items based on feedback
            Format in markdown.
            """
        )
        chain = LLMChain(llm=llm, prompt=template)
        state["feedback_notes"] = chain.run(prompt=prompt, test_report=test_report, human_feedback=human_feedback)
        logger.info("feedback_node: Successfully generated feedback notes")
    except Exception as e:
        state["feedback_notes"] = f"Error in feedback_node: {str(e)}"
        logger.error(f"feedback_node failed: {str(e)}")
    return state

def eval_node(state: Dict) -> Dict:
    try:
        llm = llm_configs["eval"]
        prompt = state.get("prompt", "")
        files_content = state.get("files_content", "No files provided.")
        template = PromptTemplate.from_template(
            """
            Evaluate the code or design files for efficiency:
            Project Plan: {prompt}
            Files Content: {files_content}
            Assess:
            - Performance metrics (e.g., runtime, memory usage)
            - Readability and maintainability
            - Usability (for design files)
            - Recommendations for improvement
            Format in markdown.
            """
        )
        chain = LLMChain(llm=llm, prompt=template)
        state["eval_report"] = chain.run(prompt=prompt, files_content=files_content)
        logger.info("eval_node: Successfully generated evaluation report")
    except Exception as e:
        state["eval_report"] = f"Error in eval_node: {str(e)}"
        logger.error(f"eval_node failed: {str(e)}")
    return state

def doc_node(state: Dict) -> Dict:
    try:
        llm = llm_configs["doc"]
        prompt = state.get("prompt", "")
        files_content = state.get("files_content", "No files provided.")
        template = PromptTemplate.from_template(
            """
            Generate documentation for the provided files or project:
            Project Plan: {prompt}
            Files Content: {files_content}
            Create:
            - README file content
            - Product documentation outline
            - Configuration file details (if applicable)
            Format in markdown.
            """
        )
        chain = LLMChain(llm=llm, prompt=template)
        state["doc_output"] = chain.run(prompt=prompt, files_content=files_content)
        logger.info("doc_node: Successfully generated documentation")
    except Exception as e:
        state["doc_output"] = f"Error in doc_node: {str(e)}"
        logger.error(f"doc_node failed: {str(e)}")
    return state

def build_execution_graph():
    builder = StateGraph(dict)
    builder.add_node("test", test_node)
    builder.add_node("feedback", feedback_node)
    builder.add_node("eval", eval_node)
    builder.add_node("doc", doc_node)
    builder.set_entry_point("test")
    builder.add_edge("test", "feedback")
    builder.add_edge("feedback", "eval")
    builder.add_edge("eval", "doc")
    builder.add_edge("doc", END)
    return builder.compile()

def run_execution_agent(prompt: str, files_content: str = "", human_feedback: str = "") -> Dict:
    try:
        result = build_execution_graph().invoke({
            "prompt": prompt,
            "files_content": files_content,
            "human_feedback": human_feedback
        })
        logger.info("run_execution_agent: Successfully completed execution")
        return result
    except Exception as e:
        logger.error(f"run_execution_agent failed: {str(e)}")
        return {"error": f"Execution agent failed: {str(e)}"}