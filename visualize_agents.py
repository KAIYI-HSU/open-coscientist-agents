
import sys
import os

# Add the current directory to sys.path to make imports work
sys.path.append(os.getcwd())

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage
from typing import Any, List, Optional

# Mock LLM to avoid needing actual API keys
class MockLLM(BaseChatModel):
    def _generate(self, messages: List[BaseMessage], stop: Optional[List[str]] = None, run_manager: Any = None, **kwargs: Any) -> Any:
        return "Mock response"

    @property
    def _llm_type(self) -> str:
        return "mock"

mock_llm = MockLLM()

# Import agents
from coscientist.supervisor_agent import build_supervisor_agent
from coscientist.configuration_agent import build_configuration_agent
from coscientist.literature_review_agent import build_literature_review_agent
from coscientist.generation_agent import build_generation_agent, IndependentConfig, CollaborativeConfig
from coscientist.reflection_agent import build_deep_verification_agent
from coscientist.evolution_agent import build_evolution_agent
from coscientist.meta_review_agent import build_meta_review_agent
from coscientist.final_report_agent import build_final_report_agent
from coscientist.ranking_agent import _build_debate_agent
from coscientist.reasoning_types import ReasoningType

def print_agent_graph(name, graph):
    print(f"\n{'='*20} {name} {'='*20}\n")
    try:
        graph.get_graph().print_ascii()
    except Exception as e:
        print(f"Error printing graph for {name}: {e}")

# 1. Supervisor Agent
print_agent_graph("Supervisor Agent", build_supervisor_agent(mock_llm))

# 2. Configuration Agent
print_agent_graph("Configuration Agent", build_configuration_agent(mock_llm))

# 3. Literature Review Agent
print_agent_graph("Literature Review Agent", build_literature_review_agent(mock_llm))

# 4. Generation Agent (Independent)
ind_config = IndependentConfig(field="biology", reasoning_type=ReasoningType.ANALOGY, llm=mock_llm)
print_agent_graph("Generation Agent (Independent)", build_generation_agent("independent", ind_config))

# 5. Generation Agent (Collaborative)
col_config = CollaborativeConfig(
    agent_names=["agent1", "agent2"],
    agent_fields={"agent1": "bio", "agent2": "chem"},
    agent_reasoning_types={"agent1": ReasoningType.ANALOGY, "agent2": ReasoningType.FIRST_PRINCIPLES},
    llms={"agent1": mock_llm, "agent2": mock_llm},
    max_turns=2
)
print_agent_graph("Generation Agent (Collaborative)", build_generation_agent("collaborative", col_config))

# 6. Reflection Agent
print_agent_graph("Reflection Agent", build_deep_verification_agent(llm=mock_llm, review_llm=mock_llm))

# 7. Evolution Agent (Evolve from Feedback)
print_agent_graph("Evolution Agent (Feedback)", build_evolution_agent("evolve_from_feedback", mock_llm))

# 8. Evolution Agent (Out of the Box)
print_agent_graph("Evolution Agent (Out of the Box)", build_evolution_agent("out_of_the_box", mock_llm))

# 9. Meta Review Agent
print_agent_graph("Meta Review Agent", build_meta_review_agent(mock_llm))

# 10. Final Report Agent
print_agent_graph("Final Report Agent", build_final_report_agent(mock_llm))

# 11. Debate Agent (Ranking)
# _build_debate_agent is internal, but we can access it since we imported it
print_agent_graph("Debate Agent", _build_debate_agent(["scientist"], {"scientist": mock_llm}))
