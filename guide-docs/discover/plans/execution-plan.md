# Module 2: Execution Plan

## Files to change

### 1. `build_index.py` — Implement `split_into_rules()`
Fill in the function that parses the cleaned handbook markdown and extracts one passage per rule. Uses the given `RULE_ID_PATTERN` regex to find rule headings, extracts text from after one heading to before the next, and returns a list of dicts with `rule_id`, `title`, `text`, and `full_content`.

### 2. `handbook_search.py` — Implement `search()` and `found_rule_ids()`
Fill in two functions:
- `search(question)`: Embeds the question using the given `embed_question()`, queries the Chroma collection via `open_collection()`, converts distances to scores (1 - distance, clamped to [0, 1]), and returns the top 5 passages with metadata and scores
- `found_rule_ids(reply, passages)`: Uses regex to find all rule IDs in the reply, filters to keep only IDs present in the passages, and returns them in the order they appear in the reply

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module2.py` — All 6 tests must pass (live test skipped without RUN_LIVE=1)
2. **Index build:** `uv run build_index.py` — Must complete successfully and report "Rules indexed: 12"
3. **Integration test 1:** `uv run ask.py "What is my meal limit?" --as E012` — Must cite FIN-001, with citations showing only rules mentioned in reply
4. **Integration test 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012` — Must show no citation for FIN-099 (made-up ID)
5. **Code quality:** `uv run check.py` — All checks must pass

## What will NOT be done

- No changes to the given helpers: `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()` in the two files
- No changes to `handler.py`, `gemini_client.py`, `main.py`, or the UI files — they already integrate the search correctly
- No changes to `tests/test_module2.py` (locked test file)
- No new features beyond the three required functions — extra functionality suggested at the end only

## Implementation order

1. First: `split_into_rules()` in `build_index.py` — This is foundational; the index build and all tests depend on it
2. Second: `search()` in `handbook_search.py` — Needed for the handler to retrieve passages
3. Third: `found_rule_ids()` in `handbook_search.py` — Filters citations to prevent showing made-up rule IDs

This order lets us test each piece incrementally: split the handbook, build the index, then test search and citation filtering.
