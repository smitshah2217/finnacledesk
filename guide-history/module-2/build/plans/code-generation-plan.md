# Module 2: Code Generation Plan

# Module 2: Code Generation Plan

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer()` to get matches with positions
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Extract text from the end of one heading to the start of the next (or end of document for last rule)
- [x] Strip whitespace from each rule's text
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Return list of dicts with rule_id, title, text, full_content

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with the vector using `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract results from the query response (ids, distances, metadatas)
- [x] For each result, build a passage dict with metadata fields (rule_id, title, text, source) plus score
- [x] Calculate score as max(0.0, min(1.0, 1 - distance)) to clamp to [0, 1]
- [x] Return list of passages (already in best-first order from Chroma)

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from passages into a set for fast lookup
- [x] Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply, in order
- [x] Filter the found IDs to keep only those in the passages set
- [x] Remove duplicates while preserving order (first occurrence wins)
- [x] Return the filtered list

## Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify all 6 tests pass (live test skipped)
- [x] Fix any failures before proceeding

## Step 5: Build the index
- [x] Execute `uv run build_index.py`
- [x] Verify it completes with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

## Step 6: Run integration tests
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Verify only rule IDs mentioned in reply appear in citations
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations (made-up ID filtered out)

## Step 7: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any linting or type issues

## Step 8: Write test report
- [x] Document the real output from each test run
- [x] Quote the actual terminal output showing pass/fail results
- [x] Include the full output from the integration tests showing citations
