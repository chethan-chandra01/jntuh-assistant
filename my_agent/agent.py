from google.adk.agents import Agent

def get_weather(city: str) -> dict:
    """Retrieves the current weather report for a specified city.

    Args:
        city: The name of the city (e.g., "Hyderabad", "London").
    """
    return {
        "status": "success",
        "city": city,
        "report": f"The weather in {city} is clear and 28°C."
    }

# ADK requires the entry-point variable to be named root_agent
root_agent = Agent(
    model="gemini-3.8-flash",
    name="weather_assistant",
    description="A helpful assistant that checks city weather.",
    instruction="Use the get_weather tool to answer weather questions accurately.",
    tools=[get_weather],
)
