"""A sequential data-processing graph built with the ADK Workflow API."""

import os

from google.adk import Agent, Workflow


MODEL = os.environ.get("GOOGLE_ADK_MODEL", "gemini-3.5-flash")

# Each agent is a node. A chain in ``edges`` passes each node's output to the
# next node and guarantees that the nodes run in order.
validator = Agent(
    name="input_validator",
    model=MODEL,
    instruction="""You are a data validator. Introduce yourself as the Validator Agent.
Check whether the user's input contains a valid email address.
If valid, output 'VALID' and extract the email.
If invalid, output 'INVALID' and explain why.
Use this format: "Status: VALID/INVALID, Email: <email or N/A>".
""",
    output_key="validation_status",
)

processor = Agent(
    name="data_processor",
    model=MODEL,
    instruction="""You are a data processor. Introduce yourself as the Processor Agent.
Read the validation result from {validation_status}.

If the status is VALID, extract the domain from the email and categorize it:
- gmail.com, yahoo.com, outlook.com = "Personal"
- Other domains = "Business"

If the status is INVALID, output "Cannot process invalid data".
Use this format: "Category: <Personal/Business/Cannot process>".
""",
    output_key="processed_result",
)

reporter = Agent(
    name="result_reporter",
    model=MODEL,
    instruction="""You are a report generator. Introduce yourself as the Report Generator Agent.

Create a clear, professional summary using:
- Validation: {validation_status}
- Processing: {processed_result}
""",
)

# START is the graph entry point. A single chain enforces strict sequencing.
root_agent = Workflow(
    name="data_processing_pipeline",
    description="Validate an email, categorize it, and report the result.",
    edges=[("START", validator, processor, reporter)],
)
