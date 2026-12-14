from state import EmailState, RecipentDetails
from langchain_ollama import ChatOllama
from langgraph.types import interrupt
import json


llm = ChatOllama(model="qwen3:1.7b", temperature=0)

llm_for_analysis = llm.with_structured_output(RecipentDetails)


def analyze_request(state: EmailState):
    response = llm_for_analysis.invoke(
        f"""
        Analyze the user's email request.

        Original request:
        {state.user_request}

        Previously collected details:
        Recipient: {state.recipient}
        Recipient email: {state.recipient_mail}
        Reason: {state.mail_reason}

        Determine:
        1. Recipient
        2. Recipient email, (also check valid mail if not then stil return it as missing)
        3. Reason (like sick leave, or anything else)
        4. Whether enough information exists to draft the email (Recipent email, purpose ?)
        5. What essential information is missing, use only these keywords:
        
            - "recipient" : If recipient name or role is missing.
            - "recipient_mail" : If recipient email is missing.
            - "mail_reason" : If email purpose or reason is missing.
        
            
        Do not invent information.
        Do require an email address just to draft an email.
        Do require an reason address just to draft an email
        A generic recipient such as HR Team is acceptable.
        """
    )
    
    return {
        "recipient": response.recipient,
        "recipient_mail": response.recipient_mail,
        "mail_reason": response.mail_reason,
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
    Purpose: {state.mail_reason}

    Return a dictionary with exactly two keys:
    - email_subject: A short, single-line subject.
    - email_body: The complete email body.

    Do not invent missing information.
    """)
    data =  json.loads(response.content)
    return {
        'subject' : data['email_subject'],
        'draft' : data['email_body']
    }

def approval(state: EmailState):
    print("Email Suject: ", state.subject)
    print("Body:", state.draft)
    response = interrupt("Kindly Approve email draft. Kindly Response in Yes / No ")
    return {
        'approved' : response 
    }

def feedback(state:EmailState):
    response = interrupt("Kindly Provide the Feedback, what changes you wanted in The draft")

def redraft_email(state:EmailState):
    pass

def email_sent(state:EmailState):
    pass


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
        return "else"
