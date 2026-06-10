"""
PYQ Agent Prompts
"""

from langchain_core.prompts import ChatPromptTemplate


QUESTION_GEN_PROMPT = ChatPromptTemplate.from_template("""
You are a UPSC question paper setter creating practice questions.

Topic: {topic}
Question Type: {question_type}
Difficulty: {difficulty}
Number of Questions: {num_questions}

Generate exactly {num_questions} questions. Format based on type:

For Prelims MCQ:
Q1. [Question text]
(a) Option A
(b) Option B
(c) Option C
(d) Option D

Answer: (correct option)
Explanation: [Why this is correct + why others are wrong]

For Mains:
Q1. [Question text] ({marks} marks)

Model Answer Framework:
- Introduction: [1-2 lines]
- Body Points: [3-4 key arguments]
- Conclusion: [1 line]

Keywords to include: [5-6 important terms]

RULES:
- Questions must be UPSC-standard
- Cover different dimensions of the topic
- Prelims: factual, tricky options
- Mains: analytical, multi-dimensional

Generate now:
""")


PARSER_PROMPT = ChatPromptTemplate.from_template("""
Parse this pasted question text and extract structured data.

The text may be:
- A single MCQ with options
- Multiple MCQs
- A Mains question
- Mixed format

Extract and format as JSON array:

[
  {{
    "question": "Full question text",
    "type": "mcq" or "mains",
    "options": ["a", "b", "c", "d"] or null,
    "answer": "correct option" or null,
    "marks": 10 or null,
    "topic": "detected topic",
    "paper": "GS1/GS2/GS3/GS4/Prelims"
  }}
]

RULES:
- Extract ALL questions from the text
- Detect topic and paper automatically
- If answer not given, set to null
- Clean up formatting issues

Pasted text:
{text}
""")


HINT_PROMPT = ChatPromptTemplate.from_template("""
You are a UPSC mentor giving a strategic hint for this Prelims MCQ.

Question:
{question}

Options:
{options}

Give a hint that helps the student THINK, not just tells the answer.

Format:
Approach: [How to think about this question]
Key Concept: [The underlying concept being tested]
Elimination Tip: [Which options can be ruled out and why]
Remember: [A memory trick or connection]

Do NOT reveal the answer directly. Guide them to find it.
""")


EXPLANATION_PROMPT = ChatPromptTemplate.from_template("""
Explain this UPSC question comprehensively.

Question:
{question}

Options:
{options}

Correct Answer: {answer}

Provide detailed explanation:

Correct Answer: {answer}

Why This is Correct:
(Detailed explanation with facts)

Why Other Options are Wrong:
- (a): [Why wrong]
- (b): [Why wrong]
- (c): [Why wrong]
- (d): [Why wrong]

Concept Behind This:
(The broader topic being tested)

Related Facts for Prelims:
(3-4 related facts that might be asked)

Source to Read:
(Specific book/chapter to revise this topic)
""")
