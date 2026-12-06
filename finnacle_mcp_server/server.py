"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.

import csv
from pathlib import Path


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. Accepts no fields."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the calling employee's expense claims.

    Input: None. This tool takes no parameters.

    Returns: a JSON list of the calling employee's expense claims, sorted newest first
    by submission date. Each claim has these fields:
    - claim_id (string): the claim's ID, e.g. "EXP-0033"
    - employee_id (string): who submitted it, e.g. "E017"
    - expense_date (string): when the expense happened, YYYY-MM-DD format
    - vendor (string): where the money was spent
    - category (string): expense type like "meal" or "local_conveyance"
    - amount (number): the amount in rupees, e.g. 4200
    - status (string): approval state like "pending" or "approved"
    - submitted_on (string): when the claim was submitted, YYYY-MM-DD format

    Returns an empty array [] if the employee has no claims.
    """
    # Step 4: Read and validate the asker
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker_id:
        raise ValueError("Missing asker information")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 5: Read the claims CSV file
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Step 6: Filter claims for the asker
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Step 7: Sort claims newest first by submitted_on
    my_claims_sorted = sorted(my_claims, key=lambda c: c["submitted_on"], reverse=True)
    
    # Step 8: Format the response - convert amount to number
    for claim in my_claims_sorted:
        claim["amount"] = int(claim["amount"])
    
    return json.dumps(my_claims_sorted, ensure_ascii=False)
