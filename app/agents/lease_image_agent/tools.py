import os
import json
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def resolve_manager_email(provided: str):
    if not provided or provided == "string":
        return os.getenv("DEFAULT_MANAGER_EMAIL")
    return provided


# ---------- TOOL: EMAIL ----------
def send_missing_fields_email_tool(manager_email, missing_fields, extracted):
    sender = os.getenv("EMAIL_SENDER")
    password = os.getenv("EMAIL_PASSWORD")

    manager_email = resolve_manager_email(manager_email)

    body = f"""
Missing Fields:
{missing_fields}

Extracted Data:
{json.dumps(extracted, indent=2)}
"""

    if not sender or not password:
        print("⚠ Email preview:\n", body)
        return {"result": "email_preview"}

    msg = MIMEMultipart()
    msg["From"] = sender
    msg["To"] = manager_email
    msg["Subject"] = "Missing Lease Fields Alert"
    msg.attach(MIMEText(body, "plain"))

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(sender, password)
    server.sendmail(sender, manager_email, msg.as_string())
    server.quit()

    return {"result": "email_sent"}


# ---------- TOOL: APPEND DATASET ----------
def append_to_dataset_tool(extracted):
    output_path = "outputdata/lease_dataset.csv"
    df_new = pd.DataFrame([extracted])

    if not os.path.exists(output_path):
        df_new.to_csv(output_path, index=False)
    else:
        df_old = pd.read_csv(output_path)
        df_all = pd.concat([df_old, df_new], ignore_index=True)
        df_all.to_csv(output_path, index=False)

    return {"result": "dataset_updated"}
