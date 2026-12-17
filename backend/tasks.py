
from crewai import Task


def create_tasks(agents, topic, audience, tone):

    # Task 1: Research
    research_task = Task(
        description=f"""
        Conduct comprehensive research on this topic:

        TOPIC: {topic}

        Requirements:
        1. Identify important facts and findings.
        2. Explain the benefits and applications.
        3. Identify challenges and limitations.
        4. Find recent developments where relevant.
        5. Include reliable source URLs.
        6. Clearly distinguish verified information
           from uncertain claims.
        7. Do not invent statistics or sources.

        Target audience: {audience}
        """,

        expected_output=(
            "A detailed research report containing key findings, "
            "benefits, challenges and relevant source URLs."
        ),

        agent=agents["research"]
    )

    # Task 2: Content Strategy
    strategy_task = Task(
        description=f"""
        Create a professional content strategy using
        the research report.

        TOPIC: {topic}
        TARGET AUDIENCE: {audience}
        TONE: {tone}

        Requirements:
        1. Create an engaging article outline.
        2. Identify the target audience.
        3. Organize the article into sections.
        4. Suggest meaningful headings.
        5. Define the main message of the article.
        """,

        expected_output=(
            "A structured content strategy with target audience, "
            "article outline, headings and key messages."
        ),

        agent=agents["strategist"],
        context=[research_task]
    )

    # Task 3: Article Writing
    writing_task = Task(
        description=f"""
        Write a complete professional article.

        TOPIC: {topic}
        TARGET AUDIENCE: {audience}
        WRITING TONE: {tone}

        Follow the research report and content strategy.

        Requirements:
        1. Write an engaging introduction.
        2. Follow the approved article outline.
        3. Explain each section clearly.
        4. Use relevant examples.
        5. Avoid unnecessary repetition.
        6. Include a meaningful conclusion.
        7. Do not introduce unsupported facts.
        """,

        expected_output=(
            "A complete, well-structured article with title, "
            "introduction, headings, detailed content and conclusion."
        ),

        agent=agents["writer"],
        context=[research_task, strategy_task]
    )

    # Task 4: Editing and Fact Checking
    editing_task = Task(
        description="""
        Carefully review the generated article.

        Compare factual claims with the original research.

        Requirements:
        1. Correct grammar and spelling.
        2. Improve sentence clarity.
        3. Remove repeated information.
        4. Identify unsupported claims.
        5. Flag claims that cannot be verified.
        6. Correct misleading statements where evidence permits.
        7. Preserve relevant source references.
        8. Provide the complete revised article.
        9. Include a short editorial review report.

        Never claim that a statement is verified if the
        available research does not support it.
        """,

        expected_output=(
            "A complete edited article and an editorial report "
            "containing corrections and fact-checking observations."
        ),

        agent=agents["editor"],
        context=[research_task, writing_task]
    )

    # Task 5: SEO Optimization
    seo_task = Task(
        description=f"""
        Create SEO optimization for the reviewed article.

        TOPIC: {topic}

        Requirements:
        1. Generate an SEO-friendly title.
        2. Write a meta description.
        3. Identify one primary keyword.
        4. Suggest secondary keywords.
        5. Recommend SEO-friendly headings.
        6. Suggest an appropriate URL slug.
        7. Keep keywords relevant to the article.
        8. Avoid keyword stuffing.

        Include the final reviewed article in your output.
        """,

        expected_output=(
            "SEO title, meta description, primary keyword, "
            "secondary keywords, suggested headings, URL slug "
            "and the final reviewed article."
        ),

        agent=agents["seo"],
        context=[research_task, strategy_task, writing_task, editing_task]
    )

    return [
        research_task,
        strategy_task,
        writing_task,
        editing_task,
        seo_task
    ]
