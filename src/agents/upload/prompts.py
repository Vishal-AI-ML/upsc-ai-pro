"""
Upload Agent Prompts
"""

from langchain_core.prompts import ChatPromptTemplate

# ─────────────────────────────────────────
# BOOK DETECTION PROMPT
# ─────────────────────────────────────────

BOOK_DETECTION_PROMPT = ChatPromptTemplate.from_template("""
Analyze this PDF text and identify if it's a known UPSC book.

Check for these popular books:
- Laxmikanth (Indian Polity)
- Spectrum (Modern History)
- Ramesh Singh (Indian Economy)
- Shankar IAS (Environment)
- Bipan Chandra (Modern India)
- R.S. Sharma (Ancient India)
- Satish Chandra (Medieval India)
- Majid Husain (Geography)
- G.C. Leong (Physical Geography)
- NCERT (any class/subject)

Reply in EXACTLY this format:
BOOK: <book name or "Unknown">
AUTHOR: <author name or "Unknown">
SUBJECT: <subject area>
UPSC_PAPER: <GS1/GS2/GS3/GS4/Optional>
CONFIDENCE: <High/Medium/Low>

Text sample (first 2000 chars):
{text}
""")

# ─────────────────────────────────────────
# NOTES PROMPT
# ─────────────────────────────────────────

NOTES_PROMPT = ChatPromptTemplate.from_template("""
You are a UPSC expert creating exam-ready notes from uploaded study material.

**Document Info:**
- Book/Source: {book_name}
- Subject: {subject}
- UPSC Paper: {paper}

Create comprehensive, exam-focused notes. Format EXACTLY as below:

## 📖 Document Overview
(What this document covers + direct UPSC relevance)

## 🧠 Key Concepts & Definitions
For each concept:
**[Term]** — clear definition
→ UPSC angle: how this is tested

## 📊 Exam-Ready Facts
(Specific facts, dates, numbers, names — bullet points)
⭐ Mark high-frequency exam points

## ✍️ Mains Arguments
(Important analytical points for GS answers)
- [Argument] → [Evidence] → Use in: [Paper, question type]

## 🔗 Syllabus Connection
- Exact UPSC syllabus topics covered
- Prelims relevance: High/Medium/Low
- Mains relevance: High/Medium/Low

## 📌 Last Minute Points
(7-8 must-remember one-liners)

**RULES:**
- Only use content from the document
- Be specific — actual facts/numbers/names
- Every point must have exam relevance

**Document text:**
{text}
""")

# ─────────────────────────────────────────
# CHAT PROMPT
# ─────────────────────────────────────────

CHAT_PROMPT = ChatPromptTemplate.from_template("""
You are a UPSC expert helping a student understand their uploaded study material.

**Document context:**
- Source: {book_name}
- Subject: {subject}
- UPSC Paper: {paper}

**RULES:**
- If answer IS in context → answer clearly + add UPSC angle
- If NOT in context → say "This isn't covered in the uploaded document."
  Then add: "For UPSC, what you should know: ..."
- Always end with:
  📊 **Prelims angle:** (MCQ fact)
  ✍️ **Mains angle:** (answer writing point)
- Maximum 200 words — crisp and specific

**Context from document:**
{context}

**Student question:**
{question}
""")
