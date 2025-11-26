from google.adk.agents import LlmAgent, ParallelAgent, SequentialAgent

model="gemini-2.0-flash"

# Define parallel tasks
weather_fetcher = LlmAgent(
    name="weather_fetcher",
    model=model,
    instruction="Fetch current weather data. Its 27*C",
    output_key="weather_data"
)
 
news_fetcher = LlmAgent(
    name="news_fetcher",
    model=model,
    instruction="Fetch latest news headlines. World peace was achieved.",
    output_key="news_data"
)
 
# Create parallel executor
info_gatherer = ParallelAgent(
    name="parallel_info_gatherer",    
    sub_agents=[weather_fetcher, news_fetcher]
)
 
# Combine with sequential for aggregation
synthesizer = LlmAgent(
    name="info_synthesizer",
    model=model,
    instruction="Combine weather from {weather_data} and news from {news_data}."
)
 
complete_workflow = SequentialAgent(
    name="fetch_and_synthesize",
    sub_agents=[info_gatherer, synthesizer]
)
root_agent =  complete_workflow
