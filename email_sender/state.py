from pydantic import BaseModel, Field

class EmailState(BaseModel):
    user_request:str ='',
    sender_name :str = '',
    recipient:str = ''
    recipient_mail:str = ''
    mail_reason:str = ''
    draft:str = ''
    subject: str =''
    feedback: str = ''
    approved:str = ''
    is_complete: bool = False
    missing_information: list[str] = [] 



class RecipentDetails(BaseModel):
    recipient: str = Field(
        default="",
        description="Name or role of the person receiving the email"
    )


    recipient_mail: str = Field(
        default="",
        description="Recipient's email address, if provided"
    )

    mail_reason: str = Field(
        default="",
        description="Purpose or reason for writing the email"
    )

    sender_name: str = Field(
        default="",
        description="Sender Name"
    )

    is_complete: bool = Field(
        description="Whether enough information is available to draft the email, there is no missing value ?"
    )

    missing_information: list[str] = Field(
        default=[],
        description="List of essential missing information"
    )