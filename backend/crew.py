
import os
import logging

from dotenv import load_dotenv
from crewai import Crew, Process

from backend.agents import create_agents
from backend.tasks import create_tasks

load_dotenv()

logger = logging.getLogger(__name__)


def is_temporary_provider_error(error):
    """
    Detect temporary API errors.
    """

    message = str(error).lower()

    temporary_errors = [
        "503",
        "unavailable",
        "high demand",
        "429",
        "rate limit",
        "resource exhausted",
        "too many requests"
    ]

    return any(item in message for item in temporary_errors)


def run_content_crew(topic, audience, tone, provider):

    logger.info("Starting content generation with %s", provider)

    # Create agents
    agents = create_agents(provider=provider)

    # Create tasks
    tasks = create_tasks(
        agents=agents,
        topic=topic,
        audience=audience,
        tone=tone
    )

    # Create crew
    content_crew = Crew(
        agents=list(agents.values()),
        tasks=tasks,
        process=Process.sequential,
        verbose=False
    )

    # Execute workflow
    result = content_crew.kickoff()

    # Collect outputs
    output_names = [
        "research",
        "strategy",
        "article",
        "editing",
        "seo"
    ]

    outputs = {}

    for name, task in zip(output_names, tasks):
        if task.output:
            outputs[name] = task.output.raw
        else:
            outputs[name] = ""

    return {
        "topic": topic,
        "research": outputs["research"],
        "strategy": outputs["strategy"],
        "article": outputs["article"],
        "editing": outputs["editing"],
        "seo": outputs["seo"],
        "final_output": result.raw
    }


def generate_content(
    topic,
    audience="General Readers",
    tone="Professional"
):

    # First attempt: Gemini
    try:
        return run_content_crew(
            topic,
            audience,
            tone,
            provider="gemini"
        )

    except Exception as error:

        if not is_temporary_provider_error(error):
            logger.exception("Gemini generation failed.")
            raise

        logger.warning(
            "Gemini temporarily unavailable. Switching to Groq."
        )

        # Check Groq API key
        if not os.getenv("GROQ_API_KEY"):
            raise RuntimeError(
                "Gemini is unavailable and GROQ_API_KEY "
                "is not configured."
            ) from error

        # Second attempt: Groq
        try:
            return run_content_crew(
                topic,
                audience,
                tone,
                provider="groq"
            )

        except Exception:
            logger.exception("Groq fallback also failed.")
            raise
