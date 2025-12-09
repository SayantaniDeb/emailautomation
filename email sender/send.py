from __future__ import print_function
import base64, os, time, random, csv
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from dotenv import load_dotenv

# Load env file
load_dotenv("config.env")

ATTACHMENT = os.getenv("RESUME")

# Subject rotation
SUBJECTS = [
    "AI Engineer / Full-Stack Developer – Open to Opportunities",
    "Backend / AI Engineer Roles – Seeking Positions",
    "Looking for AI / Software Engineering Openings",
    "AI Engineer / DevRel Developer – Career Inquiry",
    "Software Engineer / AI Roles – Open to Opportunities",
    "Exploring AI / Full-Stack Developer Opportunities",
    "Backend Developer / AI Engineer – Interested in Your Team",
]

# Read emails
with open("emails.txt") as f:
    emails = [e.strip() for e in f.readlines() if e.strip()]

# Gmail API scope
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]

# Setup Gmail API
def gmail_service():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds:
        flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
        creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)

# Human-like delay
def human_delay():
    delay = random.randint(3, 8)
    print(f"[delay] Waiting {delay} seconds...")
    time.sleep(delay)

# Build email body
def email_body(company):
    return f"""<html><body style="font-family: Calibri, Segoe UI, sans-serif; line-height: 1.5; color: #000;">
<p>Hi there,</p>

<p>I'm looking for <strong>AI Engineer / Full-Stack Developer</strong> opportunities and would be interested in learning about relevant openings at your organization.</p>

<p>Currently, I'm an Agentic AI Full-Stack Developer at <strong>Tata Consultancy Services (TCS)</strong>. Previously, I worked as a DevRel Engineer at <strong>QuickBlox</strong> and completed an SDE internship at <strong>Amazon</strong>.</p>

<p><strong>Tech Stack:</strong></p>
<ul>
<li><strong>Backend:</strong> FastAPI, Python, Node.js, microservices architecture</li>
<li><strong>Frontend:</strong> React, TypeScript, real-time dashboards</li>
<li><strong>AI/ML:</strong> LangChain, LangGraph, multi-agent systems</li>
<li><strong>Cloud:</strong> AWS (EC2, DynamoDB, Cognito), GCP</li>
</ul>

<p><strong>What I've worked on:</strong></p>
<ul>
<li>Built multi-agent AI systems with LangChain and LangGraph for enterprise automation at TCS</li>
<li>Developed FastAPI microservices for streaming pipelines and vector search</li>
<li>Created React dashboards with real-time AI interactions and secure authentication</li>
<li>Built AI chatbot demos and improved developer experience as DevRel Engineer at QuickBlox</li>
</ul>

<p>I'm open to any location. I'm currently based in Kolkata, West Bengal, with a preference for remote work.</p>

<p>My resume is attached for your reference. If there are any relevant openings in your organization, please let me know.</p>

<p>Thanks in advance!<br>
<strong>Sayantani Deb</strong><br>
+91-9064088473<br>
<a href="https://linkedin.com/in/sayantani-deb">linkedin.com/in/sayantani-deb</a><br>
<a href="https://github.com/SayantaniDeb">github.com/SayantaniDeb</a>
</p>
</body></html>
"""

# Build email MIME
def create_message(receiver):
    company = receiver.split("@")[1].split(".")[0].title()
    subject = random.choice(SUBJECTS).format(company=company)
    body = email_body(company)

    message = MIMEMultipart()
    message["to"] = receiver
    message["subject"] = subject
    message.attach(MIMEText(body, "html"))

    # Attach resume
    if ATTACHMENT and os.path.exists(ATTACHMENT):
        part = MIMEBase("application", "octet-stream")
        part.set_payload(open(ATTACHMENT, "rb").read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f"attachment; filename={ATTACHMENT}")
        message.attach(part)

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    return {"raw": raw}, subject

# Logging to CSV
def log(email, subject, status):
    with open("sent_log.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([email, subject, status, time.strftime("%Y-%m-%d %H:%M:%S")])

# Send email
def send_email(service, email):
    try:
        msg, subject = create_message(email)
        service.users().messages().send(userId="me", body=msg).execute()
        print(f"[sent] {email} | {subject}")
        log(email, subject, "sent")
    except Exception as e:
        print(f"[ERROR] {email}: {e}")
        log(email, subject, "failed")

# Run sequence
if __name__ == "__main__":
    service = gmail_service()

    for e in emails:
        human_delay()
        send_email(service, e)
