import os
import streamlit as st
from jinja2 import Environment, meta
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.messages import HumanMessage
import re

# Page Config
st.set_page_config(layout="wide", page_title="CoScientist Prompt Playground")

# Constants
PROMPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "coscientist", "prompts")

# Mapping Agents to Prompts
AGENT_PROMPT_MAPPING = {
    "Supervisor Agent": ["supervisor_decision"],
    "Configuration Agent": ["research_config"],
    "Literature Review Agent": ["topic_decomposition"],
    "Generation Agent": ["independent_generation", "collaborative_generation"],
    "Reflection Agent": ["desk_reject", "cause_and_effect", "assumption_decomposer", "deep_verification"],
    "Evolution Agent": ["evolve_from_feedback", "out_of_the_box"],
    "Meta Review Agent": ["meta_review_tournament", "top_hypotheses_review"],
    "Final Report Agent": ["final_report"],
    "Debate Agent": ["tournament", "simulated_debate"]
}

def load_prompt_content(prompt_name):
    """Loads the content of a markdown prompt file."""
    filepath = os.path.join(PROMPTS_DIR, f"{prompt_name}.md")
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            return f.read()
    return f"Error: File {filepath} not found."

def get_variables(template_str):
    """Extracts undeclared variables from a Jinja2 template string."""
    env = Environment()
    try:
        ast = env.parse(template_str)
        return list(meta.find_undeclared_variables(ast))
    except Exception as e:
        st.error(f"Error parsing template: {e}")
        return []

def init_llm(provider, api_key, model_name, base_url=None):
    """Initializes the LLM based on user settings."""
    if provider == "OpenAI":
        return ChatOpenAI(api_key=api_key, model=model_name)
    elif provider == "Custom (OpenAI Compatible)":
        return ChatOpenAI(api_key=api_key, base_url=base_url, model=model_name)
    return None

# Sidebar Configuration
st.sidebar.title("Settings")

# LLM Settings
st.sidebar.subheader("LLM Configuration")
provider = st.sidebar.selectbox("Provider", ["OpenAI", "Custom (OpenAI Compatible)"])
api_key = st.sidebar.text_input("API Key", type="password")
model_name = st.sidebar.text_input("Model Name", value="gpt-4o")
base_url = None
if provider == "Custom (OpenAI Compatible)":
    base_url = st.sidebar.text_input("Base URL", value="http://localhost:11434/v1")

# Agent & Prompt Selection
st.sidebar.subheader("Prompt Selection")
selected_agent = st.sidebar.selectbox("Select Agent", list(AGENT_PROMPT_MAPPING.keys()))
selected_prompt_name = st.sidebar.selectbox("Select Prompt", AGENT_PROMPT_MAPPING[selected_agent])

# Main Content
st.title(f"Prompt Playground: {selected_agent}")
st.subheader(f"Prompt: {selected_prompt_name}")

# Load Prompt
if "current_prompt_content" not in st.session_state or st.session_state.get("current_prompt_name") != selected_prompt_name:
    st.session_state["current_prompt_content"] = load_prompt_content(selected_prompt_name)
    st.session_state["current_prompt_name"] = selected_prompt_name

# Prompt Editor
prompt_content = st.text_area("Template Editor", value=st.session_state["current_prompt_content"], height=300)

# Extract Variables
variables = get_variables(prompt_content)
variables.sort()

# Variable Inputs
st.subheader("Variables")
input_values = {}

# Helper for mock data
mock_defaults = {
    "goal": "Discover a new material for high-efficiency solar cells.",
    "hypothesis": "Perovskite structure ABX3 with A=Cs, B=Pb, X=I will show high stability and efficiency.",
    "field": "Materials Science",
    "reasoning_type": "scientific",
    "subtopics": "1. Perovskite stability\n2. Lead-free alternatives",
    "meta_review": "Previous research focused on organic-inorganic hybrids.",
    "literature_review": "Recent studies show CsPbI3 is stable at high temperatures.",
    "assumption_research": "Research confirms that CsPbI3 has a cubic phase that is unstable at room temperature without additives.",
    "reasoning": "The cubic phase allows for better charge transport.",
    "assumptions": "1. Cubic phase is required for efficiency.\n2. Additives do not degrade performance.",
    "predictions": "1. Efficiency > 20%.\n2. Stability > 1000 hours.",
    "ratings": "Hypothesis 1 (ELO: 1500)\nHypothesis 2 (ELO: 1400)",
    "debates": "Debate 1: H1 vs H2. Winner: H1.",
    "reviews": "Review 1: Good logic but lacks experimental data.",
    "top_hypotheses": "1. CsPbI3 doped with Br.\n2. Sn-based perovskites.",
    "hypotheses_by_ranking": "1. H1 (1500)\n2. H2 (1400)",
    "top_ranked_hypotheses": "Detailed info for H1...",
    "review_1": "Strong theoretical backing.",
    "review_2": "Potential toxicity issues.",
    "hypothesis_1": "Hypothesis A",
    "hypothesis_2": "Hypothesis B",
    "max_subtopics": "3",
    "previous_meta_review": "None",
    "total_actions": "10",
    "latest_actions": "Reflected on H1",
    "total_hypotheses": "5",
    "num_unranked_hypotheses": "2",
    "num_meta_reviews": "1",
    "new_hypotheses_since_meta_review": "2",
    "total_matches_played": "5",
    "total_rounds_played": "1",
    "top_3_elo_ratings": "[1500, 1450, 1400]",
    "max_elo_rating": "1500",
    "num_elo_ratings_over_1400": "3",
    "median_elo_rating": "1450",
    "cosine_similarity_trajectory": "Increasing",
    "cluster_count_trajectory": "Stable",
    "literature_review_subtopics_completed": "3"
}

if variables:
    cols = st.columns(2)
    for i, var in enumerate(variables):
        default_val = mock_defaults.get(var, "")
        with cols[i % 2]:
            input_values[var] = st.text_area(f"{var}", value=default_val, height=100)
else:
    st.info("No variables found in this template.")

# Render Preview
st.subheader("Preview")
try:
    env = Environment()
    template = env.from_string(prompt_content)
    rendered_prompt = template.render(**input_values)
    st.markdown(f"```markdown\n{rendered_prompt}\n```")
except Exception as e:
    st.error(f"Error rendering template: {e}")
    rendered_prompt = None

# Execution
st.subheader("Execution")
if st.button("Run with LLM"):
    if not api_key:
        st.error("Please provide an API Key in the sidebar.")
    elif rendered_prompt:
        try:
            with st.spinner("Calling LLM..."):
                llm = init_llm(provider, api_key, model_name, base_url)
                response = llm.invoke(rendered_prompt)
                st.success("Response Generated!")
                st.markdown("### Output")
                st.markdown(response.content)
        except Exception as e:
            st.error(f"Error calling LLM: {e}")
