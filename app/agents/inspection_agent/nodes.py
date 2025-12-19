import os
import json
import pandas as pd
import smtplib
import re

from dotenv import load_dotenv
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from app.agents.inspection_agent.state import InspectionState
from app.agents.inspection_agent.llm import get_llm

load_dotenv()


# -------------------------
# SAFE JSON EXTRACTOR
# -------------------------
def extract_json(raw_text: str):
    matches = re.findall(r"\{(?:[^{}]|(?:\{[^{}]*\}))*\}", raw_text, re.DOTALL)
    if not matches:
        raise ValueError("No JSON found in LLM output")
    return json.loads(matches[-1])


# -------------------------
# NODE 1: READ DATASET
# -------------------------
def node_read_dataset(state: InspectionState):
    dataset_path = os.getenv("INSPECTION_DATASET_PATH")
    if not dataset_path:
        raise ValueError("INSPECTION_DATASET_PATH not set")

    df = pd.read_csv(dataset_path)
    return {"df": df}

#-------------------------
# Dataframe Chunking Utility

def chunk_dataframe(df, chunk_size: int):
    for i in range(0, len(df), chunk_size):
        yield df.iloc[i:i + chunk_size]

# -------------------------
# NODE 2: LLM INSPECTION
# -------------------------
def node_llm_inspection(state: InspectionState):

    df = state["df"]
    llm = get_llm()

    all_inspections = []

    for idx, chunk in enumerate(chunk_dataframe(df, chunk_size=20), start=1):
        lease_data = chunk.to_dict(orient="records")

        prompt = f"""
You are a Lease Inspection & Manager Notification AI Agent.

--------------------------------
STRICT OUTPUT RULES:
--------------------------------
You MUST return ONLY one JSON object.
Never return explanations, markdown, comments, or text outside the JSON.
Do NOT wrap in ```json fences.
Do NOT output multiple JSON objects.

MANDATORY JSON FORMAT:
{{
  "inspection": [
    {{
      "Apartment": "<Apartment>",
      "Status": "<Due | Overdue | Not Due>",
      "Reason": "<Reason>"
    }}
  ]
}}

If unsure, still return valid JSON with empty strings.

--------------------------------
TASK DETAILS
--------------------------------
Determine today's date internally.

LeaseInspectionData (chunk {idx}):
{json.dumps(lease_data, indent=2)}

Inspection Frequency Rules:
- Water Inspection: every 1 year
- Floor Inspection: every 4 years
- Last Painted: every 2 years
- Electricity Maintenance: every 3 years

Steps:
1. Determine today's date internally.
2. Identify whether inspection is Due / Overdue / Not Due.
3. Create short, meaningful Reason text.
4. Prioritize apartments where Lease Status = "Ended".
5. Return ONLY the JSON in the required format.
"""


        response = llm.invoke(prompt)
        llm_json = extract_json(response.content)

        inspections = llm_json.get("inspection", [])
        all_inspections.extend(inspections)

    return {"llm_output": {"inspection": all_inspections}}



# -------------------------
# NODE 3: SEND EMAIL
# -------------------------
def node_send_email(state: InspectionState):

    sender = os.getenv("EMAIL_SENDER")
    password = os.getenv("EMAIL_PASSWORD")

     # ✅ SAFE manager email resolution
    manager_email = state.get("manager_email")
    if not manager_email or manager_email == "string":
        manager_email = os.getenv("DEFAULT_MANAGER_EMAIL")
    inspections = state["llm_output"]["inspection"]

    # -------------------------
    # PROFESSIONAL EMAIL BODY
    # -------------------------
    total = len(inspections)
    overdue = sum(1 for i in inspections if i["Status"].lower() == "overdue")
    not_due = total - overdue

    lines = []
    for i in inspections:
        lines.append(
            f"Apartment: {i['Apartment']}\n"
            f"Status: {i['Status']}\n"
            f"Remarks: {i['Reason']}\n"
        )

    details = "\n".join(lines)

    body = f"""
Dear Property Manager,

Please find below the inspection status report for the apartments based on the latest lease and maintenance data.

Summary:
- Total Apartments Reviewed: {total}
- Overdue Inspections: {overdue}
- Not Due / Up to Date: {not_due}

--------------------------------------------
Apartment Inspection Details
--------------------------------------------
{details}
--------------------------------------------

Note:
Apartments marked as "Overdue" require immediate inspection scheduling to ensure compliance and safety.

Please let us know if you would like assistance in planning or prioritizing these inspections.

Best regards,
Lease Inspection Automation System
"""

    if not sender or not password:
        print("\n⚠ EMAIL PREVIEW:\n", body)
        return {"result": "email_preview"}

    msg = MIMEMultipart()
    msg["From"] = sender
    msg["To"] = manager_email
    msg["Subject"] = "Lease Inspection Alert"
    msg.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender, password)
        server.sendmail(sender, manager_email, msg.as_string())
        server.quit()
        return {"result": "email_sent"}
    except Exception as e:
        print("Email failed:", e)
        return {"result": "email_failed"}


# -------------------------
# NODE 4: SAVE OUTPUT
# -------------------------
def node_save(state: InspectionState):

    os.makedirs("outputdata", exist_ok=True)
    out_path = "outputdata/inspection_output.csv"

    df_new = pd.DataFrame(state["llm_output"]["inspection"])

    if not os.path.exists(out_path) or os.path.getsize(out_path) == 0:
        df_new.to_csv(out_path, index=False)
    else:
        df_old = pd.read_csv(out_path)
        pd.concat([df_old, df_new], ignore_index=True).to_csv(out_path, index=False)

    return {"result": "saved"}
