from google.adk.agents import LlmAgent
from pydantic import BaseModel, Field


# 1. Define the Output Schema
class SentimentAnalysis(BaseModel):
    """Results of sentiment analysis."""
    sentiment: str = Field(
        description="Overall sentiment: POSITIVE, NEGATIVE, or NEUTRAL."
    )
    confidence: float = Field(
        description="Confidence score between 0 and 1."
    )
    summary: str = Field(
        description="One-sentence summary of the text."
    )
 
# 2. Create Agent with Schema
root_agent = LlmAgent(
    name="sentiment_analyzer",
    model="gemini-3.5-flash",
    instruction="Analyze the user's text and provide sentiment analysis in JSON format.",
    output_schema=SentimentAnalysis,  # Enforce JSON output
    output_key="analysis_result"      # Store in state['analysis_result']
) 
