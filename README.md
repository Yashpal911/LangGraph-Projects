# LangGraph Projects

A collection of projects built with LangGraph and LangChain. This repository
will be expanded with more agentic and workflow-based applications over time.

## Projects

### Email Sender

A command-line email assistant that analyzes a natural-language request, asks
for missing details, drafts the message with a local Ollama model, supports
feedback and redrafting, and sends the approved email through SMTP.

Additional LangGraph projects will be added to this repository as separate
folders, with their own setup and usage instructions.

## Features

- Extracts the recipient, recipient email, email purpose, and sender name
- Uses LangGraph interrupts to collect missing information interactively
- Drafts and redrafts professional emails
- Requires explicit approval before sending
- Supports follow-up feedback on the draft
- Sends email using SMTP over SSL
- Keeps conversation state for the duration of a session

## Why I Created This

I created this project to explore how AI agents and workflow graphs can handle
real-world tasks beyond a simple chat prompt. Writing emails often requires
multiple inputs, user confirmation, and revisions, so it is a useful example of
a stateful application with human interaction.

The project also demonstrates how to combine a local LLM with external actions:
the model analyzes and drafts the email, while LangGraph controls the workflow
and SMTP performs the final send operation.

## What I Learned

Building this project helped me learn:

- How to model application state with Pydantic and LangGraph
- How to create graph nodes and conditional routing
- How LangGraph interrupts can pause a workflow for user input
- How to preserve and update state across multiple conversation turns
- How to use structured outputs from an LLM
- How to integrate a local Ollama model into a Python application
- How to ask for approval before performing an external action
- How to send email securely through SMTP over SSL
- How environment variables help keep credentials out of source code

## Workflow

```text
START
  |
  v
Analyze request
  |
  +-- Missing details --> Ask question --> Analyze request
  |
  +-- Details complete --> Draft email --> Approval
                                         |
                                         +-- Yes --> Send email --> END
                                         |
                                         +-- No --> Feedback --> Redraft --> Approval
                                         |
                                         +-- Invalid answer --> Approval again
```

## Project Structure

```text
LangGraph-Projects/
|-- email_sender/
|   |-- main.py       # Command-line entry point
|   |-- graph.py      # LangGraph nodes and routing
|   |-- nodes.py      # Request analysis, drafting, approval, and SMTP logic
|   `-- state.py      # Pydantic state models
|-- .env              # Local SMTP configuration (not committed)
`-- README.md
```

## Requirements

- Python 3.10 or newer
- [Ollama](https://ollama.com/) running locally
- The `qwen3:1.7b` Ollama model
- An SMTP account, such as Gmail
- A virtual environment (recommended)

## Installation

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install langgraph langchain-ollama pydantic python-dotenv
```

Install and run Ollama, then download the model used by the project:

```powershell
ollama pull qwen3:1.7b
```

Keep Ollama running in the background while using the application.

## SMTP Configuration

Create a `.env` file in the repository root:

```dotenv
smtp_server=smtp.gmail.com
port=465
sender_email=your-email@gmail.com
password=your-app-password
```

For Gmail, use an app password rather than your normal account password. Enable
the account setting required for app passwords and keep the generated value
secret.

Never commit `.env` or credentials to Git. The repository's `.gitignore` already
excludes `.env` files.

## Usage

Run the CLI from the repository root:

```powershell
cd email_sender
python main.py
```

Enter an email request in natural language. For example:

```text
You: Send an email to my manager saying that I need sick leave tomorrow
```

The assistant identifies missing details and asks for them through interactive
prompts. It then:

1. Shows the generated subject and body.
2. Asks you to approve by entering `yes` or `no`.
3. If rejected, asks what changes are needed.
4. Redrafts the email and asks for approval again.
5. Sends the email only after approval.

## Example Request

The following request includes all required information:

```text
You: Write a professional follow-up email to hr@example.com for HR Team.
My name is Alex, and I want to follow up on my software engineer application.
Send it on their behalf.
```

The request should contain or collect:

- Recipient name or role
- Valid recipient email address
- Email purpose
- Sender name

## Troubleshooting

### Ollama model is unavailable

Confirm that Ollama is running and the model is installed:

```powershell
ollama list
ollama pull qwen3:1.7b
```

### SMTP authentication fails

- Confirm `sender_email` and `password` in `.env`
- Use an SMTP app password for Gmail
- Verify that `port` is `465` for implicit TLS
- Confirm that the SMTP provider allows access from your network

### Email does not arrive

Check the recipient address, provider spam folder, sender-account security
notifications, and SMTP account sending limits.