"""
PYQ Agent - AI question generation, smart parser, hints, explanations
"""

import re
import json
import logging

from src.core.llm import get_llm
from src.agents.pyq.prompts import (
    QUESTION_GEN_PROMPT, PARSER_PROMPT, HINT_PROMPT, EXPLANATION_PROMPT
)

logger = logging.getLogger(__name__)


def generate_questions(
    topic: str,
    question_type: str = "mcq",
    difficulty: str = "medium",
    num_questions: int = 5,
    marks: int = 10,
):
    """Generate practice questions (streaming)."""
    if not topic or not topic.strip():
        yield "Please provide a topic to generate questions."
        return
    
    try:
        chain = QUESTION_GEN_PROMPT | get_llm()
        for chunk in chain.stream({
            "topic": topic.strip(),
            "question_type": question_type,
            "difficulty": difficulty,
            "num_questions": num_questions,
            "marks": marks,
        }):
            if hasattr(chunk, "content"):
                yield chunk.content
    except Exception as e:
        logger.error(f"Question generation failed: {e}")
        yield "Could not generate questions. Please try again."


def parse_questions(text: str) -> list[dict]:
    """Parse pasted question text into structured format."""
    if not text or not text.strip():
        return []
    
    try:
        chain = PARSER_PROMPT | get_llm()
        res = chain.invoke({"text": text.strip()}).content
        
        json_match = re.search(r'\[[\s\S]*\]', res)
        if json_match:
            questions = json.loads(json_match.group())
            return questions
        
        return []
    
    except json.JSONDecodeError as e:
        logger.error(f"JSON parse failed: {e}")
        return []
    except Exception as e:
        logger.error(f"Question parsing failed: {e}")
        return []


def get_hint(question: str, options: list[str]):
    """Get strategic hint for MCQ (streaming)."""
    if not question or not question.strip():
        yield "Please provide a question."
        return
    
    options_text = "\n".join([f"({chr(97+i)}) {opt}" for i, opt in enumerate(options)])
    
    try:
        chain = HINT_PROMPT | get_llm()
        for chunk in chain.stream({
            "question": question.strip(),
            "options": options_text,
        }):
            if hasattr(chunk, "content"):
                yield chunk.content
    except Exception as e:
        logger.error(f"Hint generation failed: {e}")
        yield "Could not generate hint. Please try again."


def get_explanation(question: str, options: list[str], answer: str):
    """Get detailed explanation for MCQ (streaming)."""
    if not question or not question.strip():
        yield "Please provide a question."
        return
    
    options_text = "\n".join([f"({chr(97+i)}) {opt}" for i, opt in enumerate(options)])
    
    try:
        chain = EXPLANATION_PROMPT | get_llm()
        for chunk in chain.stream({
            "question": question.strip(),
            "options": options_text,
            "answer": answer,
        }):
            if hasattr(chunk, "content"):
                yield chunk.content
    except Exception as e:
        logger.error(f"Explanation generation failed: {e}")
        yield "Could not generate explanation. Please try again."


PRELIMS_TOPICS = [
    "Fundamental Rights", "Directive Principles", "Constitutional Amendments",
    "Parliament Procedures", "Judiciary System", "Panchayati Raj",
    "Constitutional Bodies", "Emergency Provisions",
    "Revolt of 1857", "Indian National Congress", "Gandhi Movements",
    "Revolutionary Movements", "Socio-Religious Reforms", "Post-Independence",
    "Monsoon System", "Indian Rivers", "Soil Types", "Natural Vegetation",
    "Mineral Resources", "Agriculture Patterns", "Climate Regions",
    "Banking System", "Monetary Policy", "Fiscal Policy", "Budget Concepts",
    "Inflation Types", "Balance of Payments", "Economic Reforms",
    "Biodiversity Hotspots", "Protected Areas", "Climate Change",
    "Environmental Conventions", "Pollution Control", "Renewable Energy",
    "Space Missions", "Defence Technology", "Biotechnology",
    "Nuclear Energy", "IT and Telecom", "Health and Disease",
]

MAINS_TOPICS = [
    "Indian Culture and Heritage", "Modern Indian History", "World History",
    "Indian Society", "Women and Population", "Urbanization",
    "Indian Constitution", "Governance Issues", "Social Justice",
    "International Relations", "India and Neighbours", "Bilateral Relations",
    "Indian Economy", "Agriculture Issues", "Infrastructure",
    "Science and Technology", "Environment and Ecology", "Disaster Management",
    "Internal Security", "Cyber Security",
    "Ethics Basics", "Attitude and Aptitude", "Civil Service Values",
    "Emotional Intelligence", "Case Studies", "Ethical Dilemmas",
]


def get_topic_suggestions(question_type: str = "mcq") -> list[str]:
    """Get topic suggestions based on question type."""
    if question_type.lower() in ["mcq", "prelims"]:
        return PRELIMS_TOPICS
    return MAINS_TOPICS


def process_question_batch(questions: list[dict]) -> list[dict]:
    """Add hints and analysis to a batch of questions."""
    results = []
    
    for q in questions:
        result = q.copy()
        
        if not result.get("topic"):
            result["topic"] = "General"
        
        if not result.get("paper"):
            result["paper"] = "Prelims" if result.get("type") == "mcq" else "Mains"
        
        results.append(result)
    
    return results
