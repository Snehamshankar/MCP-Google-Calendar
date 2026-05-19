import json
import os
from openai import OpenAI
from dotenv import load_dotenv

# Load .env file
load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

SYSTEM_PROMPT = """
You are a Google Calendar assistant.

Convert user input into STRICT JSON with:
intent (optional) : event requested by user [list, create, delete, none]
title : heading of the event.
start_time (optional)
end_time (optional)
description (optional) : one to two lines comment on event.
month (optional) : months of the year ["January","February","March","April","May","June","July","August","September","October","November","December"]
day (optional) : days of the week ["today","tomorrow","yesterday","day after tomorrow","monday","tuesday","wednesday","thursday","friday","saturday","sunday"]
ordinal (optional) : time period mentioned by user ["next", "upcoming"]

Return ONLY valid JSON.
"""

def parse_intent(user_message: str) -> dict:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0.2,
    )
    
    print(response.choices[0].message.content)

    return json.loads(response.choices[0].message.content)
