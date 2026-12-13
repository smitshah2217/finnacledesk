# Module 2: Requirements

## Goal

Build retrieval-augmented generation (RAG) for the FinnacleDesk: the desk answers Finance questions by searching the company handbook, finding relevant rules, giving them to Gemini as context, and showing only real sources. This prevents Gemini from inventing rule IDs and lets the finance team verify every answer against the handbook.

## Functional Requirements

### FR1: Split handbook into searchable rules
The system must parse the Finance handbook and extract each rule as a separate passage for indexing. Each passage contains the rule ID (e.g., FIN-001), title (e.g., Meals), the rule's text (from after its heading to before the next ### heading), and the full content that gets embedded (ID, title, and text combined).

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that the saved handbook yields exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies that FIN-001 has title "Meals", includes "2,500" in its text, and doesn't include "FIN-003" (proving text stops at the next rule).

### FR2: Find relevant passages by semantic similarity
Given a question, the system must embed it as a vector and search the indexed handbook passages, returning the top 5 most relevant passages ranked by semantic similarity. Each passage includes the rule metadata (ID, title, text, source) and a similarity score from 0 to 1, where 1 means perfect match and 0 means unrelated. The score is calculated as 1 minus the cosine distance from Chroma, clamped to [0, 1].

**Test:** `test_the_closest_rule_comes_first()` uses a fake embedder that makes the question vector point at FIN-003, and checks that FIN-003 comes first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` confirms passages are sorted by score descending, scores are in [0, 1], and each passage has all required fields.

### FR3: Show only verified sources
The system must extract rule IDs from Gemini's reply and filter them to include only IDs that the search actually found. This prevents showing made-up rule IDs (like FIN-099) as sources. The returned IDs preserve the order they first appear in the reply, matching how Gemini cited them.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` gives a reply mentioning FIN-099 and FIN-001, with passages containing only FIN-001 and FIN-003, and checks that the result is ["FIN-001"]. `test_a_made_up_rule_is_never_shown_as_a_source()` integrates with the handler to verify that a reply mentioning both FIN-001 (found) and FIN-099 (made up) shows only FIN-001 as a citation.

## Guardrails

### GR1: No rule ID invention
**What must never happen:** A made-up rule ID (one that wasn't in the search results) must never appear in the citations list, even if Gemini mentions it in the reply.

**How code enforces it:** The `found_rule_ids()` function uses plain Python (no AI call) to extract rule IDs from the reply using regex, then filters the list to include only IDs present in the passages the search returned. The handler uses this filtered list to build citations, so if Gemini invents FIN-099, it's excluded.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` mocks the search to return FIN-001 and FIN-011, mocks Gemini to reply with "FIN-001" and "FIN-099", and verifies that citations contain only FIN-001.

### GR2: Text boundary integrity
**What must never happen:** One rule's text must never include the next rule's heading or content, which would corrupt the search results by mixing unrelated rules.

**How code enforces it:** The `split_into_rules()` function uses `RULE_ID_PATTERN` to find all rule headings, extracts text from after one heading to before the next heading (or end of document for the last rule), and strips whitespace. The pattern matches only level-3 headings (###) with the rule ID format.

**Test:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text includes its own limit ("2,500") but doesn't include "FIN-003", proving the boundary is correct.

### GR3: Score accuracy
**What must never happen:** Similarity scores outside [0, 1], or scores that don't reflect actual cosine similarity, would mislead the confidence calculation and confuse users.

**How code enforces it:** The `search()` function converts each Chroma distance to a score using `max(0.0, min(1.0, 1 - distance))`, which clamps negative distances (edge case) to 0 and ensures the range is valid. Cosine distance of 0 becomes score 1 (identical), distance of 1 becomes score 0 (orthogonal).

**Test:** `test_the_closest_rule_comes_first()` checks that a near-perfect match has score > 0.99. `test_passages_are_best_first_with_all_their_fields()` verifies all scores are in [0, 1] range.

## Summary

This module makes the desk answer from the handbook instead of Gemini's memory. By splitting the handbook into individual rules, searching by meaning (embeddings and cosine similarity), and filtering out invented rule IDs, the system ensures every source shown is real and verifiable. The finance team can trust the citations.
