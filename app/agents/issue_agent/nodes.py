import os
import json
import pandas as pd
import re

from langgraph.types import interrupt
from app.agents.issue_agent.state import IssueState
from app.agents.issue_agent.llm import get_llm

OUTPUT_DIR = "outputdata"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "compliance_suggestions.csv")


def extract_json(raw_text: str):
    matches = re.findall(r"\{(?:[^{}]|(?:\{[^{}]*\}))*\}", raw_text, re.DOTALL)
    if not matches:
        raise ValueError("LLM returned no JSON.")
    return json.loads(matches[-1])


# -------------------------
# NODE 1: LLM ANALYSIS
# -------------------------
def node_llm_issue_analysis(state: IssueState):

    prompt = f"""
You are an issue severity classification assistant.

You MUST analyze the issue and populate ALL fields.
Do NOT return null values.

STRICT OUTPUT RULES:
- Return ONLY valid JSON
- Do NOT include explanations
- Severity and Suggestion MUST be non-null strings

Return JSON in this EXACT format:

{{
  "LeaseID": "{state['lease_id']}",
  "PropertyName": "{state['property_name']}",
  "Issue": "{state['issue']}",
  "Status": "{state['status']}",
  "Severity": "<Critical | High | Medium | Low>",
  "Suggestion": "<Clear actionable suggestion>"
}}

Severity rules:
- Critical → safety, legal, or structural risk
- High → urgent but not life-threatening
- Medium → important but not urgent
- Low → minor issue

Issue to analyze:
"{state['issue']}"
"""


    llm = get_llm()
    response = llm.invoke(prompt)

    return {"llm_output": extract_json(response.content)}


# -------------------------
# NODE 2: HITL REVIEW
# -------------------------
def node_human_review(state: IssueState):

    reviewed = interrupt({
        "request": "Review / edit the issue classification",
        "data": state["llm_output"]
    })

    # Preserve original state + update llm_output
    return {
        "lease_id": state["lease_id"],
        "property_name": state["property_name"],
        "issue": state["issue"],
        "status": state["status"],
        "llm_output": reviewed
    }


# -------------------------
# NODE 3: SAVE OUTPUT
# -------------------------
def node_save(state: IssueState):

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    record = state["llm_output"]

    df_new = pd.DataFrame([record])

    # Case 1: File does not exist OR is empty
    if not os.path.exists(OUTPUT_FILE) or os.path.getsize(OUTPUT_FILE) == 0:
        df_new.to_csv(OUTPUT_FILE, index=False)
        return {"result": "saved"}

    # Case 2: File exists and has content
    df_old = pd.read_csv(OUTPUT_FILE)
    df_all = pd.concat([df_old, df_new], ignore_index=True)
    df_all.to_csv(OUTPUT_FILE, index=False)

    return {"result": "saved"}

