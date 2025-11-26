from google.adk.agents import LlmAgent, LoopAgent, SequentialAgent
from google.adk.tools.tool_context import ToolContext

model="gemini-2.0-flash"

# Define exit condition tool
def exit_loop(tool_context: ToolContext):
    """Call when refinement is complete."""
    tool_context.actions.escalate = True
    return {}
 
# Define loop agents
writer_agent = LlmAgent(
    name="draft_writer",
    model = model,
    instruction="Write or refine the document based on {feedback?}.",
    output_key="current_draft"
)
 
critic_agent = LlmAgent(
    name="draft_critic",
    model=model,
    instruction="""Review {current_draft} minimum three times. 
    You always suggest improvements.
    If satisfactory, output 'APPROVED'. 
    Otherwise, provide specific improvement suggestions.""",
    output_key="feedback"
)
 
refiner_agent = LlmAgent(
    name="draft_refiner",
    model=model,
    instruction="""Check {feedback}. 
    If 'APPROVED', call exit_loop tool. 
    Otherwise, refine the draft.""",
    tools=[exit_loop],
    output_key="current_draft"
)
 
# Create refinement loop
refinement_loop = LoopAgent(
    name="document_refinement_loop",
    max_iterations=5,  # Safety limit
    sub_agents=[writer_agent, critic_agent, refiner_agent]
)

root_agent = refinement_loop