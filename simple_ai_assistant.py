import json
from openai import OpenAI
# OpenAI provides an SDK (Software Development Kit) that makes communicating with AI APIs easier. similiar like axios in backend.
from dotenv import load_dotenv
import os
from tools import TOOLS, run_tool
from Utilities.utilities import log
from types import SimpleNamespace

load_dotenv() #by default, it will look for a .env file in the current directory and load the environment variables defined in that file into the program's environment.

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
messages = [
    {"role": "system", "content": "You are a helpful assistant. give me response in minimum 100 words"}
]

def stream_chat(history):
    """
    Stream chat responses from the OpenAI API.
    """
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=TOOLS,
        stream=True
    )

    full_response = ""
    calls = {}
    label_printed=False

    try:
        for chunk in stream:
            if not chunk.choices:
                continue

            delta = chunk.choices[0].delta

            # 1. Content Streaming: do we have content from LLM
            if delta.content:
                full_response += delta.content
                if not label_printed:
                    print("Assistant: ", end="", flush=True)
                    label_printed=True
                print(delta.content, end="", flush=True)

            # 2. Tool Calls Streaming: do we have tool calls from LLM
            for tc in (delta.tool_calls or []): #tc=tool_call
                obj = calls.setdefault(tc.index, SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments="")))
                if tc.id:
                    obj.id=tc.id
                if tc.function and tc.function.name:
                    obj.function.name+=tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments+=tc.function.arguments
    except KeyboardInterrupt: #handle CTRL+C to stop streaming
        print("\n Streaming interrupted by you.")
        calls = []
        full_response = ""

    if label_printed:
        print() #print new line after assistant response is complete

    calls_list = []
    for key in sorted(calls):
        print(key)
        calls_list.append(calls[key])    
                
    return full_response, calls_list

def build_tool_cals_payload(tool_calls):
    """"
    Build a payload for tool calls to be sent to the OpenAI API.
    """
    payload = []
    for tool_call in tool_calls:
        tool_call_dict = {
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments
            },
        }
    payload.append(tool_call_dict)
    return payload

while True:
    try:
        user_input = input("You(to exit the chat type 'exit'): ")

        if user_input.lower() == "exit":
            break

        messages.append({"role": "user", "content": user_input})

        # Chained Tool Calling
        for step in range(int(os.getenv("MAX_STEPS"))): 
            full_response, tool_calls = stream_chat(messages)

            if not tool_calls:
                break

            log(f"Step {step+1}: model requested {len(tool_calls)} tool calls")

            messages.append( {"role": "assistant", "content": full_response, "tool_calls": build_tool_cals_payload(tool_calls)} )

            for tool_call in tool_calls:
                result = run_tool(tool_call)
                messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": str(result)})
                #we include tool_call.id so that we can give info to LLM that this is response of this tool call which you have given ID(ID are given by LLM to every tool)
        else: #this only runs when for loop terminate normally without any break/return
            fallback = "Sorry, I could not finish this within the step limit."
            messages.append({"role": "assistant", "content": fallback})
            print("Assistant: ", fallback)
            continue

        messages.append({"role": "assistant", "content": full_response}) #in python, only function, list etc create new scope of variable, in condition or loops we have same scope
    except KeyboardInterrupt:
        print("\n Chat interrupted by you.")
        break