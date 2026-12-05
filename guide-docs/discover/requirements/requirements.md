# Requirements: Module 2 - RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company handbook instead of from Gemini's general knowledge. The desk searches the handbook for the most relevant rules, provides them to Gemini as context, and displays only the rules that the search actually found as sources. This ensures the Finance team can verify every answer against specific handbook rules.

## Functional Requirements

### FR1: Parse handbook into rules
**What:** Split the Finance handbook into individual rules, one passage per rule.

**Details:** The handbook contains 12 rules, each with a heading that follows the pattern `### **RULE-ID Title**` (for example, `### **FIN-001 Meals**`). Each rule becomes a dictionary with:
- `rule_id`: the rule identifier (e.g., "FIN-001")
- `title`: the rule name (e.g., "Meals")
- `text`: the rule's content, from the end of its heading to the start of the next heading, with leading/trailing whitespace stripped
- `full_content`: the text that will be embedded, formatted as `"{rule_id} {title}\n\n{text}"`

**How it's tested:** The test `test_the_handbook_splits_into_its_12_rules()` checks that exactly 12 rules are returned with valid rule IDs. The test `test_each_rule_has_its_id_title_and_text()` verifies that FIN-001 has title "Meals", contains "2,500" in its text, and does not contain "FIN-003" (proving the text stopped at the next heading).

---

### FR2: Find relevant handbook passages
**What:** Given a user's question, return the TOP_K (5) most relevant handbook passages, ordered by relevance (best match first).

**Details:** The search converts the question into an embedding vector using the same Gemini model that embedded the handbook rules, then queries the ChromaDB collection using cosine similarity. Each returned passage includes:
- `rule_id`, `title`, `text`, `source`: copied from the passage's metadata in ChromaDB
- `score`: relevance score from 0 to 1, calculated as `max(0, min(1, 1 - cosine_distance))`

The score represents how closely the question matches the passage: 1.0 means nearly identical meaning, 0.0 means completely unrelated. If fewer than TOP_K passages exist in the collection, return only what's available.

**How it's tested:** The test `test_the_closest_rule_comes_first()` uses a fake embedder that points the question at FIN-003 and verifies it comes first with a score above 0.99. The test `test_passages_are_best_first_with_all_their_fields()` confirms passages are sorted by descending score, all scores are between 0 and 1, and all required fields are present.

---

### FR3: Filter rule IDs to prevent hallucinations
**What:** Extract rule IDs from Gemini's reply and return only those IDs that the search actually found, in the order the reply first mentions them.

**Details:** Gemini sometimes cites rule IDs that don't exist (such as FIN-099). This function scans the reply for all rule IDs matching the pattern `\b[A-Z]+-\d{3}\b`, filters out any ID that doesn't appear in the search results, and returns the remaining IDs in the order the reply first mentioned them (no duplicates even if the reply mentions an ID multiple times).

**How it's tested:** The test `test_only_rule_ids_the_search_found_are_kept()` gives passages containing FIN-001 and FIN-003, and a reply mentioning FIN-099 and FIN-001. It verifies only ["FIN-001"] is returned. The test `test_a_made_up_rule_is_never_shown_as_a_source()` runs the full handler flow with a reply that mentions both a real rule (FIN-001) and a fake one (FIN-099), confirming only FIN-001 appears in the citations.

---

## Guardrails

### G1: No hallucinated sources
**Risk:** Gemini might cite rule IDs that don't exist or weren't in the search results, misleading users and the Finance team.

**Mitigation:** The `found_rule_ids()` function acts as a filter: it only returns rule IDs that appear in both the reply and the passages list. The handler uses this filtered list to build citations, so a made-up ID like FIN-099 can never become a source.

**How enforced:** The test `test_a_made_up_rule_is_never_shown_as_a_source()` explicitly checks this by having Gemini mention FIN-099 (which the search never found) and verifying it doesn't appear in the response's citations list.

---

### G2: Accurate relevance scores
**Risk:** Floating-point arithmetic errors could produce scores outside the 0-1 range, breaking UI assumptions or sort order.

**Mitigation:** The score calculation uses `max(0, min(1, 1 - distance))` to clamp values strictly between 0 and 1, even if Chroma returns a small negative distance due to numerical precision.

**How enforced:** The test `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`, which would fail if any score fell outside this range.

---

### G3: Rule text boundaries preserved
**Risk:** Incorrect parsing could include one rule's content in another rule's text, causing the wrong rule to match a search.

**Mitigation:** The `split_into_rules()` function extracts text from the end of a heading to the start of the next heading (or end of file), ensuring clean boundaries. Each rule's text is independent.

**How enforced:** The test `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text does not contain "FIN-003", proving the text extraction stopped at the next rule's heading.

---

## Implementation Scope

**In scope:**
- Implementing `split_into_rules()` in `build_index.py`
- Implementing `search()` in `handbook_search.py`
- Implementing `found_rule_ids()` in `handbook_search.py`

**Out of scope (already working):**
- Downloading and cleaning the handbook (`build_index.py`)
- Embedding passages and storing in ChromaDB (`build_index.py`)
- Opening the collection and embedding questions (`handbook_search.py`)
- Integrating search results with Gemini and displaying citations (`handler.py`)
- FastAPI server, chat page, and all Module 1 functionality

**Not changing:**
- Locked test file `tests/test_module2.py`
- Any code outside the three functions listed in scope
- ChromaDB version (stays at 1.5.9)
