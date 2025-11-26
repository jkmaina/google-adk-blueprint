from google.adk.agents import LlmAgent, SequentialAgent

model="gemini-2.0-flash"

# Define pipeline steps
validator = LlmAgent(
    name="input_validator",
    model=model,    
    instruction="""You are a data validator. Introduce yourself as the Validator Agent
    Check if the user's input contains a valid email address.
    If valid, output 'VALID' and extract the email.
    If invalid, output 'INVALID' and explain why.
    Store your result in this format: "Status: VALID/INVALID, Email: <email or N/A>"
    """,    
    output_key="validation_status"
)
 
processor = LlmAgent(
    name="data_processor",
    model=model,
    instruction="""You are a data processor. Introduce yourself as the Processor Agent
    Read the validation status from: {validation_status}
    
    If status is VALID, extract the domain from the email and categorize it:
    - gmail.com, yahoo.com, outlook.com = "Personal"
    - Other domains = "Business"
    
    If status is INVALID, output "Cannot process invalid data"
    
    Output format: "Category: <Personal/Business/Cannot process>"
    """,    
    output_key="processed_result"
)
 
reporter = LlmAgent(
    name="result_reporter",
    model=model,
       instruction="""You are a report generator. 
       Introduce yourself as the Report Generator Agent
        
        Create a summary report using:
        - Validation: {validation_status}
        - Processing: {processed_result}
    
    Format as a clear, professional summary.
    """    
)
 
# Create sequential pipeline
data_pipeline = SequentialAgent(
    name="data_processing_pipeline",    
    sub_agents=[validator, processor, reporter]
)
# Export as root_agent for ADK
root_agent = data_pipeline