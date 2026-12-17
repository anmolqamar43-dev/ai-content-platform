
import os
from dotenv import load_dotenv
from crewai import Agent, LLM

from backend.tools import create_research_tool

load_dotenv()


def create_llm(provider="gemini"):
    """
    Initialize Gemini or Groq LLM.
    """

    if provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing.")

        model = os.getenv(
            "GEMINI_MODEL",
            "gemini/gemini-3.5-flash-lite"
        )

        return LLM(
            model=model,
            api_key=api_key,
            temperature=0.3,
            max_tokens=8192
        )

    elif provider == "groq":
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY is missing.")

        model = os.getenv(
            "GROQ_MODEL",
            "groq/openai/gpt-oss-120b"
        )

        return LLM(
            model=model,
            api_key=api_key,
            temperature=0.3,
            max_tokens=8192
        )

    else:
        raise ValueError(f"Unsupported provider: {provider}")


def create_agents(provider="gemini"):

    llm = create_llm(provider)
    research_tool = create_research_tool()

    research_agent = Agent(
        role="Senior Research Analyst",
        goal=(
            "Conduct detailed research on the given topic, "
            "identify important findings, benefits, challenges "
            "and collect reliable information with source URLs."
        ),
        backstory=(
            "You are an experienced research analyst who specializes "
            "in finding accurate and reliable information."
        ),
        tools=[research_tool],
        llm=llm,
        verbose=False,
        allow_delegation=False,
        max_iter=5
    )

    strategist_agent = Agent(
        role="Professional Content Strategist",
        goal=(
            "Create a logical article outline and organize "
            "research into meaningful sections."
        ),
        backstory=(
            "You transform complex research into clear "
            "and organized content plans."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
        max_iter=4
    )

    writer_agent = Agent(
        role="Professional Content Writer",
        goal=(
            "Write a detailed, engaging and informative article "
            "using research findings and content strategy."
        ),
        backstory=(
            "You create high-quality articles with clear "
            "explanations and engaging language."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
        max_iter=5
    )

    editor_agent = Agent(
        role="Senior Editor and Fact Checker",
        goal=(
            "Review grammar, clarity, consistency "
            "and factual accuracy against supplied research."
        ),
        backstory=(
            "You identify unsupported claims, grammatical errors "
            "and misleading information."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
        max_iter=4
    )

    seo_agent = Agent(
        role="SEO Content Specialist",
        goal=(
            "Optimize the article by creating SEO title, "
            "meta description, keywords and suggested headings."
        ),
        backstory=(
            "You specialize in search intent, keyword "
            "optimization and SEO content structure."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
        max_iter=4
    )

    return {
        "research": research_agent,
        "strategist": strategist_agent,
        "writer": writer_agent,
        "editor": editor_agent,
        "seo": seo_agent
    }
