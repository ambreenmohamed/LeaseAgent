import base64
import json
import os
import re
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from .llm import extract_from_image_llm
from .state import LeaseState
from pandas.errors import EmptyDataError


# ---------------- SAFE JSON PARSER ----------------
def safe_json_from_model(raw_output: str) -> dict:
    raw_output = raw_output.replace("```json", "").replace("```", "").strip()
    match = re.search(r"\{(?:[^{}]|(?:\{[^{}]*\}))*\}", raw_output, re.DOTALL)
    if not match:
        raise ValueError("No valid JSON found in LLM output")
    return json.loads(match.group(0))


# ---------------- NODE 1: EXTRACT ----------------
def node_extract(state: LeaseState):
    raw_output = extract_from_image_llm(state["image_base64"])
    extracted = safe_json_from_model(raw_output)
    return {"extracted": extracted}


# ---------------- NODE 2: VALIDATE ----------------
def node_validate(state: LeaseState):
    required = [
        "TenantName", "LeaseID", "PropertyName",
        "StartDate", "EndDate", "Rent", "Status"
    ]

    missing = [
        f for f in required
        if state["extracted"].get(f) in ("", None, "null", "None")
    ]

    return {"missing_fields": missing}


# ---------------- NODE 3A: EMAIL ----------------
def node_send_email(state: LeaseState):
    sender = os.getenv("EMAIL_SENDER")
    password = os.getenv("EMAIL_PASSWORD")

    manager_email = state.get("manager_email")
    if not manager_email or manager_email == "string":
        manager_email = os.getenv("DEFAULT_MANAGER_EMAIL")

    body = f"""
Missing Fields:
{state['missing_fields']}

Extracted Data:
{json.dumps(state['extracted'], indent=2)}
"""

    if not sender or not password:
        print("⚠ EMAIL PREVIEW:\n", body)
        return {"result": "email_preview"}

    msg = MIMEMultipart()
    msg["From"] = sender
    msg["To"] = manager_email
    msg["Subject"] = "Missing Lease Fields - Action Required"
    msg.attach(MIMEText(body, "plain"))

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(sender, password)
    server.sendmail(sender, manager_email, msg.as_string())
    server.quit()

    return {"result": "email_sent"}


# ---------------- NODE 3B: APPEND ----------------
def node_append_dataset(state: LeaseState):
    output_path = "outputdata/lease_dataset.csv"
    df_new = pd.DataFrame([state["extracted"]])

    # Case 1: File does not exist
    if not os.path.exists(output_path):
        df_new.to_csv(output_path, index=False)
        return {"result": "dataset_created"}

    # Case 2: File exists but is empty or broken
    try:
        df_old = pd.read_csv(output_path)
    except EmptyDataError:
        df_new.to_csv(output_path, index=False)
        return {"result": "dataset_recreated"}

    # Case 3: Normal append
    df_all = pd.concat([df_old, df_new], ignore_index=True)
    df_all.to_csv(output_path, index=False)

    return {"result": "dataset_updated"}
