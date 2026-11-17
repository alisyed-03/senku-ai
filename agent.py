import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from tools.analytics import (
    analyze_revenue,
    compare_months,
    get_sales_summary
)

# Load Azure credentials
load_dotenv()

client = OpenAI(
    base_url=os.environ["AZURE_OPENAI_BASE_URL"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"]
)

MODEL = os.environ["AZURE_OPENAI_DEPLOYMENT"]

# Define tools GPT-4.1-mini can request
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "analyze_revenue",
            "description": (
                "Calculate total revenue, units sold, and "
                "transactions grouped by product or region."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "group_by": {
                        "type": "string",
                        "enum": ["product", "region"]
                    }
                },
                "required": ["group_by"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compare_months",
            "description": (
                "Compare total sales revenue and transaction "
                "counts between two months in YYYY-MM format."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "month1": {
                        "type": "string",
                        "description": "First month, e.g. 2026-09"
                    },
                    "month2": {
                        "type": "string",
                        "description": "Second month, e.g. 2026-10"
                    }
                },
                "required": ["month1", "month2"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_sales_summary",
            "description": (
                "Get total transactions, units sold, "
                "revenue, average order revenue, "
                "and dataset date range."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False
            }
        }
    }
]

# Only these functions can be executed
FUNCTIONS = {
    "analyze_revenue": analyze_revenue,
    "compare_months": compare_months,
    "get_sales_summary": get_sales_summary
}


def ask_senku(question, chat_history=None):
    """Run Senku with conversation history and tool calling."""

    system_message = {
        "role": "system",
        "content": (
            "You are Senku, an intelligent AI data analyst. "
            "You analyze a retail sales database. "
            "Always use tools for questions involving actual "
            "sales data or numerical results. "
            "Never invent revenue figures. "
            "Use conversation history to understand follow-up "
            "questions and references to earlier results. "
            "If available tools cannot answer a question, "
            "explain the limitation. "
            "Do not assume correlation proves causation."
        )
    }

    messages = [system_message]

    # Add previous conversation messages
    if chat_history:
        for message in chat_history[-10:]:
            if message["role"] in ("user", "assistant"):
                messages.append({
                    "role": message["role"],
                    "content": message["content"]
                })

    messages.append({
        "role": "user",
        "content": question
    })

    tool_history = []

    for step in range(5):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message

        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        if not assistant_message.tool_calls:
            return (
                assistant_message.content or "No answer returned.",
                tool_history
            )

        for tool_call in assistant_message.tool_calls:
            function_name = tool_call.function.name

            try:
                if function_name not in FUNCTIONS:
                    raise ValueError("Tool not allowed")

                arguments = json.loads(
                    tool_call.function.arguments
                )

                result = FUNCTIONS[function_name](**arguments)

            except (
                ValueError,
                TypeError,
                KeyError,
                json.JSONDecodeError
            ) as error:
                result = {"error": str(error)}

            tool_history.append({
                "tool": function_name,
                "result": result
            })

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

    return (
        "Senku reached its tool-call limit. "
        "Try a more specific question.",
        tool_history
    )
