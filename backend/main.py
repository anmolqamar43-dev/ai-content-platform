import os
import logging
import re
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.crew import generate_content

logger = logging.getLogger(__name__)

load_dotenv()

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent


IS_VERCEL = os.getenv("VERCEL") == "1"

if IS_VERCEL:
    OUTPUT_DIR = Path("/tmp/outputs")
else:
    OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Initialize FastAPI
app = FastAPI(
    title="ContentAI Platform",
    description="AI-powered multi-agent content research and generation platform",
    version="1.0.0"
)

# Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Request model
class ContentRequest(BaseModel):

    topic: str = Field(
        min_length=3,
        max_length=300
    )

    audience: str = Field(
        default="General Readers",
        max_length=150
    )

    tone: str = Field(
        default="Professional",
        max_length=100
    )


# Homepage
@app.get("/")
def home():
    return {
        "message": "ContentAI Platform API is running!",
        "status": "success"
    }


# Health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "ContentAI Platform"
    }


# Generate content endpoint
@app.post("/api/generate")
def generate_article(request: ContentRequest):

    try:
        result = generate_content(
            topic=request.topic,
            audience=request.audience,
            tone=request.tone
        )

        required_outputs = [
            "research",
            "strategy",
            "article",
            "editing",
            "seo"
        ]

        missing_outputs = [
            key for key in required_outputs
            if not str(result.get(key) or "").strip()
        ]

        if missing_outputs:
            raise HTTPException(
                status_code=502,
                detail={
                    "message": "AI agents returned incomplete results.",
                    "missing_agents": missing_outputs
                }
            )

        report = f"""
# ContentAI - Final Research Report

## Topic
{result['topic']}

## 1. Research Findings
{result['research']}

## 2. Content Strategy
{result['strategy']}

## 3. Generated Article
{result['article']}

## 4. Editorial Review
{result['editing']}

## 5. SEO Optimization
{result['seo']}
"""

        
        safe_topic = re.sub(
            r"[^a-zA-Z0-9]+",
            "-",
            request.topic
        ).strip("-").lower()[:50]

        if not safe_topic:
            safe_topic = "content"

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

        filename = f"{safe_topic}_{timestamp}.md"

        file_path = OUTPUT_DIR / filename

        
        file_path.write_text(report, encoding="utf-8")

        return {
            "status": "success",
            "message": "Content generated successfully!",
            "topic": result["topic"],
            "research": result["research"],
            "strategy": result["strategy"],
            "article": result["article"],
            "editing": result["editing"],
            "seo": result["seo"],
            "final_output": result["final_output"],
            "report_filename": filename,
            "report_markdown": report
        }

    except HTTPException:
        raise

    except Exception as error:
        logger.exception("Content generation failed.")

        raise HTTPException(
            status_code=500,
            detail="Content generation failed. Please try again."
        )
