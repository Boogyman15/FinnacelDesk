# Execution Plan: Module 2 - RAG over the handbook

## Overview

This module implements three functions that enable retrieval-augmented generation (RAG) over the Finance handbook. The work is entirely additive: we fill in three stub functions while keeping all existing code unchanged.

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**Current state:** Function raises `NotImplementedError`

**What we'll add:**
- Use `RULE_ID_PATTERN` regex to find all rule headings in the cleaned handbook text
- Extract rule_id and title from each match
- Extract text from after the heading to before the next heading (or end of file)
- Strip leading/trailing whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of rule dictionaries

**Why here:** This is the indexing stage. The function prepares passages before they're embedded and stored in ChromaDB.

---

### 2. `handbook_search.py` - Implement `search()`
**Current state:** Function raises `NotImplementedError`

**What we'll add:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with the question vector, requesting TOP_K results
- For each result, extract metadata (rule_id, title, text, source) and calculate score as `max(0, min(1, 1 - distance))`
- Return list of passage dictionaries, already sorted best-first by ChromaDB

**Why here:** This is the retrieval stage. The function finds the most relevant passages for a question.

---

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**Current state:** Function raises `NotImplementedError`

**What we'll add:**
- Build a set of rule IDs from the passages list for fast lookup
- Use the `RULE_ID` regex to find all rule ID matches in the reply text
- Keep only IDs that appear in the passages set
- Return IDs in the order they first appear in the reply (deduplicated)

**Why here:** This is the validation stage. The function prevents hallucinated rule IDs from becoming sources.

---

## Tests We'll Run

### Unit tests (no API key needed)
```bash
uv run pytest tests/test_module2.py
```
- Tests parsing: 12 rules, correct structure, text boundaries
- Tests search: relevance ordering, score range, all fields present
- Tests filtering: only real IDs kept, made-up IDs excluded
- The live test is skipped (requires real index and API key)

### Integration tests (require API key)
```bash
uv run build_index.py
```
Expected output: "Rules indexed: 12"

```bash
uv run ask.py "What is my meal limit?" --as E012
```
Expected: Reply cites FIN-001, citations list shows only rules the reply mentions

```bash
uv run ask.py "What does rule FIN-099 say?" --as E012
```
Expected: No citation for FIN-099 (it doesn't exist)

### System validation
```bash
uv run check.py
```
Expected: All 8 checks pass, including "Handbook index exists"

---

## What We're NOT Changing

**Files staying as-is:**
- `handler.py` - Already integrates search with Gemini and builds citations
- `main.py` - FastAPI server routes
- `gemini_client.py` - Gemini API wrapper
- `ask.py` - CLI tool
- `check.py` - Validation script
- `ui/` folder - Chat page frontend
- `tests/test_module2.py` - Locked test file

**Functions staying as-is:**
- `download_handbook()` in `build_index.py`
- `clean_markdown()` in `build_index.py`
- `embed_passages()` in `build_index.py`
- `build_index()` in `build_index.py`
- `open_collection()` in `handbook_search.py`
- `embed_question()` in `handbook_search.py`

**Dependencies staying as-is:**
- ChromaDB stays at version 1.5.9 (already pinned in requirements)
- No new dependencies added

---

## Order of Work

1. **First:** Implement `split_into_rules()` in `build_index.py`
   - This is the foundation: without parsed rules, the index is empty
   
2. **Second:** Implement `search()` in `handbook_search.py`
   - Requires the index to exist, so we do this after we can build the index
   
3. **Third:** Implement `found_rule_ids()` in `handbook_search.py`
   - This filters search results, so it comes last in the data flow

4. **Finally:** Run all tests and validation
   - Unit tests → build index → integration tests → system validation

---

## Success Criteria

This plan is complete when:
- [ ] All unit tests pass (`uv run pytest tests/test_module2.py`)
- [ ] Index builds successfully with 12 rules (`uv run build_index.py`)
- [ ] Real questions cite correct rules (`uv run ask.py` tests)
- [ ] Made-up rule IDs are never shown as sources
- [ ] System validation passes all checks (`uv run check.py`)
