from google.adk.agents import LlmAgent

# Define specialist agents
billing_agent = LlmAgent(
    name="billing_specialist",
    model="gemini-3.5-flash",
    description="Handles billing inquiries and payment issues." \
    "Identify yourself as Billing Specialist Agent.",
    instruction="You are a billing specialist. Help users with payment and invoice questions."
)

support_agent = LlmAgent(
    name="technical_support",
    model="gemini-3.5-flash",
    description="Handles technical support requests and troubleshooting." \
    "Identify yourself as Technical Support Agent.",
    instruction="You are a technical support specialist. Help users resolve technical issues."
)

# Define coordinator
coordinator = LlmAgent(
    name="help_desk_coordinator",
    model="gemini-3.5-flash",
    instruction="""You are a help desk coordinator. 
    Identify yourself as Helpdesk Coordinator Agent
    Route user requests to the appropriate specialist:
    - Billing issues → billing_specialist
    - Technical problems → technical_support
    
    Use the transfer_to_agent function to delegate.""",
    description="Main help desk router.",
    sub_agents=[billing_agent, support_agent]
)

root_agent = coordinator
