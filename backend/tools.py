
import os
from dotenv import load_dotenv
from crewai_tools import TavilySearchTool

load_dotenv()


def create_research_tool():
    """
    Creates Tavily search tool for the Research Agent.
    """

    tavily_api_key = os.getenv("TAVILY_API_KEY")

    if not tavily_api_key:
        raise ValueError(
            "TAVILY_API_KEY is missing. Please add it to your .env file."
        )

    search_tool = TavilySearchTool(
        api_key=tavily_api_key,
        search_depth="advanced",
        max_results=5
    )

    return search_tool
