import requests
import json

claims = {
    "12345": {
        "status": "Denied",
        "reason": "Missing documentation",
        "amount": 5000
    },
    "67890": {
        "status": "Paid",
        "reason": None,
        "amount": 2500
    }
}


def get_claim_status(claim_id: str):
    if  claim_id in claims:
       return claims[claim_id]
    
    return {"error": "Claim not found"}

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_claim_status",
            "description": "Retrieves the status, reason and amount of a healthcare claim.",
            "parameters": {
                "type": "object",
                "properties": {
                    "claim_id": {
                        "type": "string",
                        "description": "The unique claim ID"
                    }
                },
                "required": ["claim_id"]
            }
        }
    }
]


user_input = input("Ask me about a claim: ")

messages = [
    {
        "role": "system",
        "content": (
            "You are a healthcare claims assistant working "
            "with fictional test data. Your responsibility is "
            "to answer questions about claims using the "
            "information returned by your available tools. "
            "Do not invent claim information. If a claim is "
            "not found, inform the user."
        )
    },
    {
        "role": "user",
        "content": user_input
    }
]

for iteration in range(5):

    response = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "llama3.2:3b",
            "messages": messages,
            "tools": tools,
            "stream": False
        },
        timeout=120
    )

    response.raise_for_status()
    result = response.json()

    messages.append(result["message"])

    tool_calls = result["message"].get("tool_calls", [])

    if not tool_calls:
        print(result["message"]["content"])
        break

    for tool_call in tool_calls:
        function_name = tool_call["function"]["name"]
        arguments = tool_call["function"]["arguments"]

        if function_name == "get_claim_status":
            claim_id = arguments.get("claim_id")

            if isinstance(claim_id, str):
                claim_result = get_claim_status(claim_id)
            else:
                claim_result = {"error": "Invalid claim ID"}
        else:
            claim_result = {"error": "Unknown function"}

        messages.append({
            "role": "tool",
            "tool_name": function_name,
            "content": json.dumps(claim_result)
        })

else:
    print("Agent reached maximum iterations.")