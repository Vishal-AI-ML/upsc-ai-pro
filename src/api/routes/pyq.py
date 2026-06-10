"""
PYQ routes - Question generation and practice
"""

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from src.models.schemas import (
    QuestionGenRequest, ParseRequest, ParseResponse,
    HintRequest, ExplanationRequest, TopicSuggestionsResponse
)
from src.agents.pyq.graph import (
    generate_questions, parse_questions,
    get_hint, get_explanation, get_topic_suggestions
)

router = APIRouter(prefix="/pyq", tags=["PYQ"])


@router.post("/generate")
async def generate(request: QuestionGenRequest):
    """Generate practice questions (streaming)."""
    def gen():
        for chunk in generate_questions(
            topic=request.topic,
            question_type=request.question_type,
            difficulty=request.difficulty,
            num_questions=request.num_questions,
            marks=request.marks,
        ):
            yield chunk
    
    return StreamingResponse(gen(), media_type="text/plain")


@router.post("/generate/sync")
async def generate_sync(request: QuestionGenRequest):
    """Generate practice questions (non-streaming)."""
    response = ""
    for chunk in generate_questions(
        topic=request.topic,
        question_type=request.question_type,
        difficulty=request.difficulty,
        num_questions=request.num_questions,
        marks=request.marks,
    ):
        response += chunk
    return {"response": response}


@router.post("/parse", response_model=ParseResponse)
async def parse(request: ParseRequest):
    """Parse pasted question text."""
    questions = parse_questions(request.text)
    return {"questions": questions}


@router.post("/hint")
async def hint(request: HintRequest):
    """Get hint for MCQ (streaming)."""
    def gen():
        for chunk in get_hint(request.question, request.options):
            yield chunk
    
    return StreamingResponse(gen(), media_type="text/plain")


@router.post("/hint/sync")
async def hint_sync(request: HintRequest):
    """Get hint for MCQ (non-streaming)."""
    response = ""
    for chunk in get_hint(request.question, request.options):
        response += chunk
    return {"response": response}


@router.post("/explain")
async def explain(request: ExplanationRequest):
    """Get explanation for MCQ (streaming)."""
    def gen():
        for chunk in get_explanation(request.question, request.options, request.answer):
            yield chunk
    
    return StreamingResponse(gen(), media_type="text/plain")


@router.post("/explain/sync")
async def explain_sync(request: ExplanationRequest):
    """Get explanation for MCQ (non-streaming)."""
    response = ""
    for chunk in get_explanation(request.question, request.options, request.answer):
        response += chunk
    return {"response": response}


@router.get("/topics/{question_type}", response_model=TopicSuggestionsResponse)
async def topics(question_type: str = "mcq"):
    """Get topic suggestions."""
    return {"topics": get_topic_suggestions(question_type)}
