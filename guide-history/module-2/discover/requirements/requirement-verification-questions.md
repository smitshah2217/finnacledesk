# Module 2: Requirement Verification Questions

Please answer these questions so I understand what to build. Mark your choice (A, B, C, D, or Other) and fill in the [Answer]: line under each question.

---

## Question 1: Handling rule text boundaries

When splitting the handbook into rules, a rule's text starts after its heading (e.g., "### **FIN-001 Meals**"). Where should it end?

A. At the next heading that starts with "###" (another rule heading), so each rule's text excludes the next rule's heading  
B. At any heading (###, ##, or #), so section headings like "## Expense rules" also mark boundaries  
C. At the next rule ID pattern only, ignoring section headings  
D. Include the next heading as part of the rule's text  

**Recommended: A** — The docstring says "from the end of its heading to the start of the next heading", and the test checks that FIN-001's text doesn't include "FIN-003". Section headings (## level) are not rule boundaries.

[Answer]:At the next heading that starts with "###" (another rule heading), so each rule's text excludes the next rule's heading  

---

## Question 2: Score calculation from Chroma distance

Chroma returns cosine distances. How should we convert these to scores between 0 and 1?

A. Score = 1 - distance, clamped to [0, 1] range  
B. Score = distance (use it directly)  
C. Score = 1 / (1 + distance) to normalize  
D. Other (please describe)  

**Recommended: A** — The task says "The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1." Cosine distance of 0 means identical direction, giving score 1.

[Answer]:if ngeative then clamp to 0

---

## Question 3: Ordering of found_rule_ids

When the reply mentions multiple rule IDs that were found by the search, in what order should they be returned?

A. In the order they first appear in the reply (preserving Gemini's citation order)  
B. In the order they appear in the passages list (search ranking order)  
C. Alphabetically by rule ID  
D. Other (please describe)  

**Recommended: A** — The docstring says "in the order the reply first names them", which preserves how Gemini structured the answer.

[Answer]:In the order they first appear in the reply (preserving Gemini's citation order)

---

## Question 4: Empty search results

If the handbook search finds no passages (edge case: index empty or question unmatchable), what should `search()` return?

A. An empty list []  
B. Raise an exception  
C. Return a default passage indicating "no match"  
D. Other (please describe)  

**Recommended: A** — An empty list lets the handler fall back gracefully to asking Gemini without handbook context.

[Answer]:An empty list []  

---

## Question 5: Case sensitivity in rule ID matching

When extracting rule IDs from the reply in `found_rule_ids()`, should matching be case-sensitive?

A. Yes, match exactly as written (FIN-001 ≠ fin-001)  
B. No, case-insensitive matching  
C. Normalize both to uppercase before matching  
D. Other (please describe)  

**Recommended: A** — The handbook uses consistent uppercase format (FIN-001), and the regex pattern `\b[A-Z]+-\d{3}\b` only matches uppercase. The tests expect exact matches.

[Answer]:Yes, match exactly as written (FIN-001 ≠ fin-001) 

---

## Assumptions

Based on the given files and tests, I'm making these assumptions:

1. **The handbook has exactly 12 rules** after cleaning, as the test expects, with IDs matching the pattern `[A-Z]+-\d{3}`.

2. **Each rule heading follows the format "### **RULE-ID Title**"** where the ID and title are wrapped in bold markers that the cleaning step may or may not remove.

3. **The RULE_ID_PATTERN in build_index.py** (`r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'`) extracts group 1 as rule_id and group 2 as title.

4. **Chroma's query() method** returns a dict with keys like 'ids', 'distances', 'metadatas', 'documents', each as lists indexed by result position.

5. **The score of 1.0 means perfect match** (cosine distance 0), and 0.0 means completely unrelated (cosine distance 1 or more).

6. **Rule IDs in replies are always in the standard format** (uppercase letters, hyphen, three digits), and Gemini won't use malformed IDs.

Do these assumptions match your understanding? If any need correction, please note that in your answers.
