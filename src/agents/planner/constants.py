"""
Planner Agent Constants - Attempt guidance, Optional contexts, Weak area contexts
"""

# ─────────────────────────────────────────
# ATTEMPT GUIDANCE
# ─────────────────────────────────────────

ATTEMPT_GUIDANCE = {
    "1": """
First attempt. Foundation is everything right now.
- NCERTs before any standard book — no exceptions
- Don't skip basics to seem advanced
- Syllabus coverage > answer writing at this stage
- Too many resources is the #1 killer — ONE book per subject, read it completely
- This attempt: build the base. Real competition starts attempt 2.
""",
    "2": """
Second attempt. You know the terrain — now go deeper, not wider.
- Same books, better retention. No new resources unless critical gap.
- Do a hard gap analysis: where exactly did Prelims marks bleed out?
- Answer writing must start month 1 — not month 4
- Revision cycles must be tighter — 3 full revisions minimum before Prelims
- Biggest trap: thinking new books = new results. They don't.
""",
    "3": """
Third attempt. This is serious territory — no room for the same mistakes.
- Mandatory: sit down and write exactly what went wrong in attempts 1 and 2
- If Prelims is the problem — mock test analysis is non-negotiable, daily
- If Mains is the problem — answer writing quality must jump dramatically
- Get answers evaluated externally — not just self-assessment
- Brutal truth: doing the same thing a third time will give the same result
""",
}

DEFAULT_ATTEMPT_GUIDANCE = """
4th attempt or beyond. Complete strategy reset required.
- What you've been doing clearly isn't working — identify it and stop
- Get a mentor or structured coaching — self-study alone has limits
- Diagnose precisely: Prelims failure or Mains failure? Attack that specifically
- This attempt must be fundamentally different from the previous ones
"""

# ─────────────────────────────────────────
# OPTIONAL SUBJECT CONTEXTS
# ─────────────────────────────────────────

OPTIONAL_CONTEXTS = {
    "Not decided": {
        "context": "Optional not chosen yet. Decision needed urgently.",
        "plan_instruction": """
Decide in the next 2 weeks. Not deciding is a decision to fail.
How to choose:
- Background: Your graduation subject or something you genuinely studied
- Overlap with GS: Geography (GS1), Public Admin (GS2), Sociology (GS1/2), History (GS1)
- Scoring trends: Anthropology, Geography, Pub Ad, Sociology score consistently high
- Interest: You'll spend 400+ hours on this. Pick something you won't dread.

Top 3 recommendations:
1. Geography — Scientific, map-based, heavy GS1 overlap. Abundant material.
2. Anthropology — Small syllabus, high scoring, diagrams boost marks.
3. Public Administration — Structured, GS2 overlap, good for analytical thinkers.
"""
    },
    "History": {
        "context": "History optional — large syllabus, strong GS1 overlap.",
        "plan_instruction": """
Paper 1 (Ancient & Medieval):
- Ancient: R.S. Sharma — "Ancient India"
- Medieval: Satish Chandra — "Medieval India: From Sultanate to the Mughals"

Paper 2 (Modern + World History):
- Modern India: Bipan Chandra — "India's Struggle for Independence"
- World History: Norman Lowe — "Mastering Modern World History"

Timeline: Paper 1 — 2.5 months. Paper 2 — 2 months. Revision — 1 month.
Target: 280-300/500
"""
    },
    "Geography": {
        "context": "Geography optional — excellent GS1 overlap, consistently high scoring.",
        "plan_instruction": """
Paper 1 (Physical Geography):
- Savindra Singh — "Physical Geography"
- G.C. Leong — "Certificate Physical and Human Geography"

Paper 2 (Human/Economic + India Geography):
- Majid Husain — "Geography of India" and "World Geography"

Maps: Draw one map daily. Non-negotiable.
Timeline: Paper 1 — 3 months. Paper 2 — 2 months.
Target: 300-320/500
"""
    },
    "Public Administration": {
        "context": "Public Administration — structured syllabus, strong GS2 overlap.",
        "plan_instruction": """
Paper 1: Mohit Bhattacharya — "New Horizons of Public Administration"
Paper 2: Ramesh K. Arora & Rajni Goyal — "Indian Public Administration"
Thinkers: Taylor, Fayol, Weber, Simon, Maslow — master all.
Timeline: Paper 1 — 2 months. Paper 2 — 2 months.
Target: 290-310/500
"""
    },
    "Sociology": {
        "context": "Sociology — conceptual, moderate syllabus, good scoring.",
        "plan_instruction": """
Paper 1: Haralambos & Holborn — "Sociology: Themes and Perspectives"
Paper 2: Yogendra Singh — "Modernization of Indian Tradition"
Thinkers: Marx, Durkheim, Weber, Parsons — master these first.
Timeline: Paper 1 — 2 months. Paper 2 — 1.5 months.
Target: 290-310/500
"""
    },
    "Anthropology": {
        "context": "Anthropology — small syllabus, consistently high scoring.",
        "plan_instruction": """
Paper 1: P. Nath — "Cultural Anthropology" (Part 1)
         Ember & Ember — "Anthropology"
Paper 2: P. Nath — "Cultural Anthropology" (Part 2)
Diagrams: Practice daily — they are mark multipliers.
Timeline: Paper 1 — 2 months. Paper 2 — 1.5 months.
Target: 300-330/500
"""
    },
}

# ─────────────────────────────────────────
# WEAK AREA CONTEXTS
# ─────────────────────────────────────────

WEAK_AREA_CONTEXTS = {
    "Not specified": "No weak area specified. Give balanced advice across all GS subjects.",
    "Ancient Indian History": "NCERT Class 6-7 as base. Then R.S. Sharma's 'Ancient India'. Focus on dynasties, art & architecture, inscriptions.",
    "Medieval Indian History": "NCERT Class 7 first. Then Satish Chandra's 'Medieval India'. High-yield: Delhi Sultanate, Mughal system, Bhakti-Sufi movement.",
    "Modern Indian History": "Spectrum's 'Brief History of Modern India' — best for Prelims. Cover freedom struggle timeline, socio-religious reforms, important acts.",
    "Indian Polity & Constitution": "Laxmikanth's 'Indian Polity' — chapter by chapter, no skipping. Make an amendment tracker.",
    "Indian Economy": "NCERT Class 11-12 Economics for concepts. Ramesh Singh's 'Indian Economy'. Current Economic Survey summary.",
    "Environment & Ecology": "Shankar IAS 'Environment' — cover completely. Critical: biodiversity, climate change, protected areas, international conventions.",
    "Science & Technology": "Vision IAS Monthly S&T section + PIB science releases + The Hindu S&T page. Breadth over depth.",
    "Current Affairs": "The Hindu — max 45 minutes. Vision IAS Monthly Magazine. Filter: Polity, Economy, IR, Environment, S&T. Skip everything else.",
    "Answer Writing (Mains)": "3 answers daily. Structure every time: Intro → Body (2-3 dimensions) → Conclusion. Time yourself strictly.",
    "Ethics & Integrity": "Lexicon for Ethics + GS4 by Subba Rao. Write two 150-word answers daily — no other shortcut.",
}


def get_optional_context(optional: str) -> tuple[str, str]:
    """Get context and plan instruction for optional subject."""
    if optional in OPTIONAL_CONTEXTS:
        d = OPTIONAL_CONTEXTS[optional]
        return d["context"], d["plan_instruction"]
    
    if "Literature" in optional:
        lang = optional.replace(" Literature", "")
        return (
            f"{optional} — regional language optional. High scoring for native speakers.",
            f"Use standard {lang} university textbooks. Find toppers who took {lang} Literature.\nTimeline: 2 months per paper. Target: 290-310/500"
        )
    
    return (
        f"{optional} — research specific toppers' strategies before starting.",
        f"1. Download UPSC syllabus for {optional} from upsc.gov.in\n2. Find toppers' interviews\n3. Identify 2 standard books per paper\n4. Solve last 10 years PYQs"
    )


def get_weak_context(weak: str) -> str:
    """Get context for weak areas."""
    parts = [w.strip() for w in weak.split(",")]
    return "\n".join([
        f"• {p}: {WEAK_AREA_CONTEXTS.get(p, WEAK_AREA_CONTEXTS['Not specified'])}"
        for p in parts
    ])


def get_weak_plan_instruction(weak: str, months_left: int) -> str:
    """Get plan instruction for weak areas based on time left."""
    parts = [w.strip() for w in weak.split(",")]
    results = []
    
    if months_left <= 1:
        plan_template = "1-Week Emergency Sprint:\n- Days 1-3: Read only high-yield sections\n- Days 4-5: Solve PYQs only\n- Days 6-7: Revise notes"
    elif months_left <= 3:
        plan_template = "3-Week Recovery:\n- Week 1: Read recommended source + make notes\n- Week 2: Solve 5 years PYQs + fill gaps\n- Week 3: Full revision + timed practice"
    else:
        plan_template = "4-Week Recovery:\n- Week 1: Read chapter by chapter + one-page notes\n- Week 2: Solve 5 years PYQs + mark gaps\n- Week 3: Topic-wise mock tests + fill gaps\n- Week 4: Full revision + answer writing"
    
    for p in parts:
        ctx = WEAK_AREA_CONTEXTS.get(p, WEAK_AREA_CONTEXTS["Not specified"])
        results.append(f"**{p}**\n{ctx}\n\n{plan_template}")
    
    return "\n\n".join(results)


def get_attempt_guidance(attempt_num: str) -> str:
    """Get guidance based on attempt number."""
    return ATTEMPT_GUIDANCE.get(attempt_num, DEFAULT_ATTEMPT_GUIDANCE)
