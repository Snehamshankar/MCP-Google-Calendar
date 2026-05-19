# Google Calendar AI Bot

A Python-based Google Calendar assistant that uses an LLM to parse natural language into calendar actions.

## What this project does

- Understands user prompts (for example: list, create, and delete calendar events).
- Uses Google Calendar API for event operations.
- Provides a simple Streamlit chat UI.

## Project structure

- `ui_chatbot.py` - Streamlit chat app.
- `calendar_bot.py` - Main message handler and response formatting.
- `llm_intent_parser.py` - Converts user text into structured intent using OpenAI.
- `calendar_mcp_client.py` - Google Calendar authentication and API operations.
- `credentials.json` - Google OAuth client credentials (you provide this).
- `token.json` - Generated after first successful Google auth.

## Prerequisites

- Python 3.10+
- A Google Cloud project with Calendar API enabled
- OAuth client credentials downloaded as `credentials.json`
- OpenAI API key

## Setup

1. Create and activate a virtual environment.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies.

```powershell
pip install streamlit python-dateutil python-dotenv openai google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2
```

3. Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

4. Place your Google OAuth file as `credentials.json` in the project root.

## Run the app

Start the Streamlit chatbot:

```powershell
streamlit run ui_chatbot.py
```

Then open the local URL shown in the terminal (usually `http://localhost:8501`).

On first run, Google OAuth will ask you to authorize access and create `token.json`.

## Supported intents

The parser is configured for:

- `list` - list upcoming events
- `create` - create an event
- `delete` - delete matching event by title

It can also understand optional date context like `today`, `tomorrow`, weekdays, month, `next`, and `upcoming`.

## Notes

- Keep `credentials.json`, `.env`, and `token.json` out of version control.
- If you change OAuth scopes or credentials, delete `token.json` and re-authenticate.
- Current time zone usage in event creation is set to `Asia/Kolkata` inside `calendar_mcp_client.py`.
