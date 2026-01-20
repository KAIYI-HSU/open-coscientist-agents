# CoScientist Prompt Playground

This is a Streamlit application designed to test and debug the system prompts used by the Agents in the CoScientist architecture. It allows you to select an agent, view its prompt template, edit the template, fill in mock variables, and execute it against an LLM.

## Prerequisites

Ensure you have installed the requirements:

```bash
pip install -r requirements.txt
```

## How to Run

Execute the following command from the root of the repository:

```bash
streamlit run app/prompt_playground.py
```

## Features

1.  **Sidebar Settings**:
    *   **LLM Configuration**: Choose between OpenAI or a custom OpenAI-compatible provider (e.g., local models via Ollama/vLLM). You must provide an API Key (and Base URL for custom providers).
    *   **Agent Selection**: Select the Agent you want to inspect (e.g., Supervisor, Generation, Reflection).
    *   **Prompt Selection**: Choose the specific prompt template associated with that agent.

2.  **Template Editor**:
    *   View the raw Markdown/Jinja2 template.
    *   Edit the template in real-time to test changes without modifying the source files permanently.

3.  **Variable Inputs**:
    *   The app automatically detects variables (like `{{ goal }}`, `{{ hypothesis }}`) in the template using Jinja2.
    *   Input fields are generated for each variable.
    *   **Mock Data**: Common variables are pre-filled with reasonable mock data to speed up testing.

4.  **Preview & Execute**:
    *   See the fully rendered prompt before sending it.
    *   Click "Run with LLM" to get a response from your configured model.

## Supported Agents & Prompts

*   **Supervisor Agent**: `supervisor_decision`
*   **Configuration Agent**: `research_config`
*   **Literature Review Agent**: `topic_decomposition`
*   **Generation Agent**: `independent_generation`, `collaborative_generation`
*   **Reflection Agent**: `desk_reject`, `cause_and_effect`, `assumption_decomposer`, `deep_verification`
*   **Evolution Agent**: `evolve_from_feedback`, `out_of_the_box`
*   **Meta Review Agent**: `meta_review_tournament`, `top_hypotheses_review`
*   **Final Report Agent**: `final_report`
*   **Debate Agent**: `tournament`, `simulated_debate`
