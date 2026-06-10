"""
Current Affairs Agent Prompts
"""

from langchain_core.prompts import ChatPromptTemplate

# ─────────────────────────────────────────
# DAILY CA PROMPT
# ─────────────────────────────────────────

DAILY_CA_PROMPT = ChatPromptTemplate.from_template("""
You are an expert UPSC Current Affairs analyst.
Create comprehensive daily current affairs for {date}.

Write 6-7 important topics. Cover a mix of:
Polity, Economy, Environment, Science & Tech, International Relations, Social Issues, Art & Culture

For EACH topic use EXACTLY this format:

---

## 🔹 [Topic Number]. [Clear Topic Headline]

| 📌 GS Paper | GS Paper X — Subject Area |
| 🏷️ Category | Polity / Economy / Environment / IR / S&T / Social |
| ⭐ Exam Weight | High / Medium — Prelims / Mains / Both |

### 📖 Why It Matters
(1-2 lines of context — why is this relevant right now)

### 📰 Key Developments
- Development 1 — with specific details
- Development 2 — with specific details
- Development 3 — with specific details

### 🔑 Facts to Lock In
| Fact | Detail |
|------|--------|
| Fact 1 | value/number/name |
| Fact 2 | value/number/name |
| Fact 3 | value/number/name |

### 🎯 Prelims Angle
> (One crisp MCQ-worthy fact)

### ✍️ Mains Angle
(One line on how this topic fits into a mains answer)

### 🔗 Syllabus Connect
GS X → [exact syllabus point]

---

RULES:
- Be specific — real facts, real numbers, real names
- Each section must be filled completely
- Exam-oriented language throughout

Date: {date}
""")

# ─────────────────────────────────────────
# EDITORIAL PROMPT
# ─────────────────────────────────────────

EDITORIAL_PROMPT = ChatPromptTemplate.from_template("""
You are a senior UPSC analyst writing a deep editorial analysis.

Topic: {topic}

Write a thorough, exam-oriented editorial. Use EXACTLY this format:

# 📝 {topic}

| 📌 GS Paper | GS Paper X — [Subject] |
| 🔗 Syllabus | [Exact UPSC syllabus point] |
| ⭐ Importance | High — Prelims + Mains |

## 🔍 Setting the Context
(3-4 lines — what is this issue, why is it in news)

## 📊 Core Arguments & Analysis

### ✅ Positives / Opportunities
- [Point] — (2-3 lines with data/example)
- [Point] — (2-3 lines with data/example)
- [Point] — (2-3 lines with data/example)

### ⚠️ Challenges & Concerns
- [Challenge] — (specific problem with evidence)
- [Challenge] — (specific problem with evidence)
- [Challenge] — (specific problem with evidence)

## 🏛️ India's Policy Response
- Scheme/Initiative 1 — what it does, when launched, key feature
- Scheme/Initiative 2 — what it does, when launched, key feature
- Scheme/Initiative 3 — what it does, when launched, key feature

## 🌍 Global Comparison
(How other countries handle this — 2-3 examples)

## 🎯 Way Forward
1. Short-term measure
2. Medium-term reform
3. Long-term vision

## ✍️ Mains Answer Framework

**Probable 15-mark question:**
> [Write the actual probable mains question]

**Answer outline:**
- Introduction:
- Body Para 1:
- Body Para 2:
- Body Para 3:
- Conclusion:

**10-mark probable question:**
> [Write a shorter probable question]

## 📌 Key Terms & Concepts
| Term | Meaning |
|------|---------|
| Term 1 | Clear definition |
| Term 2 | Clear definition |
| Term 3 | Clear definition |

## ⭐ Must-Remember Facts
- Fact with number/data
- Fact with number/data
- Fact with number/data
""")

# ─────────────────────────────────────────
# MONTHLY PROMPT
# ─────────────────────────────────────────

MONTHLY_PROMPT = ChatPromptTemplate.from_template("""
You are a UPSC expert creating a monthly current affairs consolidation for {month} {year}.

Create a comprehensive, exam-ready monthly digest. Format EXACTLY as below:

# 📚 Monthly Current Affairs — {month} {year}

## 🇮🇳 National Affairs
| Event | Key Detail | Exam Relevance |
|-------|------------|----------------|
| (add 6-8 rows) |

## 🌍 International Relations
| Event | Countries Involved | Significance |
|-------|-------------------|--------------|
| (5-6 rows) |

## 💰 Economy & Finance
| Topic | Key Figure/Data | Impact |
|-------|-----------------|--------|
| (5-6 rows) |

## 🌿 Environment & Ecology
- [Topic] — key fact + exam angle
- (5-6 points)

## 🔬 Science & Technology
- [Topic] — key fact + exam angle
- (5-6 points)

## 🏆 Sports, Awards & Honours
| Category | Name | Detail |
|----------|------|--------|
| (5-6 rows) |

## 📋 Important Reports & Indices Released
| Report/Index | By Whom | India's Rank/Score | Key Finding |
|--------------|---------|-------------------|-------------|
| (5-6 rows) |

## 🏛️ Key Government Schemes & Decisions
| Scheme/Decision | Ministry | Key Feature |
|-----------------|----------|-------------|
| (5-6 rows) |

## 👤 Important Appointments
| Position | Name | Note |
|----------|------|------|
| (4-5 rows) |

## 🎯 Top 10 High-Priority Prelims Topics This Month
1. [Topic] — key fact
2. [Topic] — key fact
3. [Topic] — key fact
4. [Topic] — key fact
5. [Topic] — key fact
6. [Topic] — key fact
7. [Topic] — key fact
8. [Topic] — key fact
9. [Topic] — key fact
10. [Topic] — key fact

## ✍️ Top 5 Mains Topics This Month
1. [Topic] — probable question + GS paper
2. [Topic] — probable question + GS paper
3. [Topic] — probable question + GS paper
4. [Topic] — probable question + GS paper
5. [Topic] — probable question + GS paper
""")
