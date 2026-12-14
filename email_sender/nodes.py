from state import EmailState, RecipentDetails
from langchain_ollama import ChatOllama
from langgraph.types import interrupt
import json
import smtplib
import ssl
from email.message import EmailMessage
from state import EmailState
from dotenv import load_dotenv
import os 

load_dotenv()

smtp_server = os.getenv('smtp_server')
port = os.getenv('port')
sender_email = os.getenv('sender_email')
password = os.getenv('password')





llm = ChatOllama(model="qwen3:1.7b", temperature=0)

llm_for_analysis = llm.with_structured_output(RecipentDetails)


def analyze_request(state: EmailState):
    response = llm_for_analysis.invoke(
    f"""
    Analyze the user's email request and extract the required information.

    Original Request:
    {state.user_request}

    Previously Collected Details:
    Recipient: {state.recipient}
    Recipient Email: {state.recipient_mail}
    Reason: {state.mail_reason}
    Sender Name: {state.sender_name}

    Extract the following fields:

    1. recipient: Recipient's name, team, department, or role.
    2. recipient_mail: Recipient's email address. Check whether it appears valid. If missing or invalid, mark it as missing.
    3. mail_reason: Purpose of the email (e.g., sick leave, job application, follow-up).
    4. sender_name: Name of the person sending the email.

    Rules:
    - ALL FOUR FIELDS ARE REQUIRED to draft the email.
    - Reuse previously collected information if not provided in the latest request.
    - Update existing information when the user explicitly provides new details.
    - A generic recipient like "HR Team" is acceptable.
    - Never invent names, email addresses, or other information.
    - Preserve an invalid email address as provided, but mark recipient_mail as missing.
    - Do not ask questions; only identify missing information.

    Return missing fields using ONLY these keywords:
    "recipient", "recipient_mail", "mail_reason", "sender_name".

    If all four fields are available and the email address is valid, the request is ready for drafting.
    """
    )
    return {
        "recipient": response.recipient,
        "recipient_mail": response.recipient_mail,
        "mail_reason": response.mail_reason,
        "sender_name": response.sender_name,
        "is_complete": response.is_complete,
        "missing_information": response.missing_information
    }

def ask_question(state:EmailState):
    if state.missing_information:
        ques = state.missing_information[0]     
        response = interrupt(f'Kindly Provide {ques}')
        
    return {
        ques : response
    }

def draft_email(state:EmailState):
    response = llm.invoke(f"""
    Draft a professional email using these details:
    user_message: {state.user_request}
    Recipient: {state.recipient}
    Recipient Email: {state.recipient_mail}
    Sender name: {state.sender_name}
    Purpose: {state.mail_reason}

    Return a dictionary with exactly two keys:
    - email_subject: A short, single-line subject.
    - email_body: The complete email body. not subject

    Do not invent missing information.
    """)
    data =  json.loads(response.content)

    print("Email Suject: ",  data['email_subject'])
    print("Body:",  data['email_body'])


    return {
        'subject' : data['email_subject'],
        'draft' : data['email_body']
    }

def approval(state: EmailState):
    response = interrupt("Kindly Approve email draft. Kindly Response in Yes / No ")
    return {
        'approved' : response 
    }

def feedback(state:EmailState):
    response = interrupt("Kindly Provide the Feedback, what changes you wanted in The draft")
    return {
        'feedback' : response
    }

def redraft_email(state:EmailState):
    response = llm.invoke(f'''
    Redraft the email according to user feedback:
    exisiting draft: {state.draft}
    user feedback: {state.feedback}

    Return a dictionary with exactly two keys:
    - email_subject: A short, single-line subject.
    - email_body: The complete email body.

    Do not invent missing information.
    ''')
    data = json.loads(response.content)

    print("Email Suject: ",  data['email_subject'])
    print("Body:",  data['email_body'])

    return {
        'subject' : data['email_subject'],
        'draft' : data['email_body']
    }


def email_sent(state:EmailState):
    
    msg = EmailMessage()
    msg["Subject"] = state.subject
    msg["From"] = state.sender_name
    msg["To"] = state.recipient_mail
    msg.set_content(f"{state.draft}")

    # 3. Connect and send securely
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(smtp_server, port, context=context) as server:
        server.login(sender_email, password)
        server.send_message(msg)

    print("Email sent successfully!")



# Conditional
def question_route(state:EmailState):
    return state.is_complete

def approval_route(state:EmailState):
    response = state.approved.lower()
    if response == "yes":
        return True
    elif response == "no":
        return False
    else:
        print('Please Give Valid Answer')
        return "else"
