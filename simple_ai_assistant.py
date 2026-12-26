import json
from openai import OpenAI
# OpenAI provides an SDK (Software Development Kit) that makes communicating with AI APIs easier. similiar like axios in backend.
from dotenv import load_dotenv
import os
from tools import TOOLS, FUNCTION_NAME_TO_FUNCTION_MAPPING

load_dotenv() #by default, it will look for a .env file in the current directory and load the environment variables defined in that file into the program's environment.

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
messages = [
    {"role": "system", "content": "You are a helpful assistant."}
]

while True:
    user_input = input("You(to exit the chat type 'exit'): ")
    if user_input.lower() == "exit":
        break

    messages.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=messages,
        tools=TOOLS,
    )

    
    msg=response.choices[0].message

    if msg.tool_calls:
        messages.append( msg)
        for tool_call in msg.tool_calls:
            func_name =  tool_call.function.name
            print("========= ",func_name, " is called by LLM as a External tool=========")
            func_args = json.loads(tool_call.function.arguments or "{}") #convert string arguments into dictionary
            fn=FUNCTION_NAME_TO_FUNCTION_MAPPING[func_name] #map string function name to actual function name
            fn_response = fn(**func_args) # we should pass arguemnts as key value pair, so we use ** to unpack the dictionary into key value pair.

            messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": str(fn_response)})
            #we include tool_call.id so that we can give info to LLM that this is response of this tool call which you have given ID(ID are given by LLM to every tool)

        # 2nd call to LLM with tool response, to get final answer
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            tools=TOOLS,
        )

        msg=response.choices[0].message #same variable msg, becuase what if no any tool call is there

    messages.append({"role": "assistant", "content": msg.content})
    
    print(f"Assistant: {msg.content}\n")