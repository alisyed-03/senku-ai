import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.environ["AZURE_OPENAI_BASE_URL"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"]
)

response = client.chat.completions.create(
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    messages=[
        {
            "role": "system",
            "content": "You are Senku, an intelligent AI data analyst."
        },
        {
            "role": "user",
            "content": "Introduce yourself in one sentence."
        }
    ]
)

print(response.choices[0].message.content)