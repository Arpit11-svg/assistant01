from datetime import datetime
import requests
import json
from Utilities.utilities import log


def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_city_weather(city):
    response = requests.get(f"http://wttr.in/{city}?format=3", timeout=14)
    response.raise_for_status()
    return response.text

def save_into_memory(title, content):
    with open("assistant_memory.txt", "a", encoding="utf-8") as file:
        file.write(f"Title: {title}\n")
        file.write(f"Content: {content}\n")
        file.write(f"Created at: {get_current_time()}\n")
        file.write("-" * 40 + "\n")

    return "Note saved successfully."

def read_from_memory():
    try:
        with open("assistant_memory.txt", "r", encoding="utf-8") as file:
            memory =  file.read()

            if not memory.strip():
                return "Assistant memory is empty."
            return memory

    except FileNotFoundError:
        return "No memory hash been saved yet."



TOOLS =[
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns the current date and time in the format YYYY-MM-DD HH:MM:SS.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_city_weather",
            "description": "Returns the current weather for a given city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "city to get the weather for"
                    }
                },
                "required": ["city"]
            },
        }
    },
    {
    "type": "function",
        "function": {
            "name": "save_into_memory",
            "description": "Saves a note when the user explicitly asks to save or remember something.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "A short title for the note"
                    },
                    "content": {
                        "type": "string",
                        "description": "The information to be saved"
                    }
                },
                "required": ["title", "content"]
            }
        }
    },
    {
    "type": "function",
        "function": {
            "name": "read_from_memory",
            "description": "Retrieves previously saved notes and information about the user. Use when the user asks about something they previously saved or asked you to remember.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]

FUNCTION_NAME_TO_FUNCTION_MAPPING = {
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "save_into_memory": save_into_memory,
    "read_from_memory": read_from_memory,
}
# becuase we get function/tool name in string format from LLM response, to run actual function/tool we need actaul function, so we defined a mapping of function name to actual function.

def run_tool(tool_call):
    func_name =  tool_call.function.name
    func_args = {}
    print("========= ",func_name, " is called by LLM as an External tool=========")

    try:
        func_args = json.loads(tool_call.function.arguments or "{}") #convert string arguments into dictionary
        log(f" {func_name}({func_args})")
        fn=FUNCTION_NAME_TO_FUNCTION_MAPPING[func_name] #map string function name to actual function name
        fn_response = fn(**func_args) # we should pass arguemnts as key value pair, so we use ** to unpack the dictionary into key value pair.
    except Exception as e:
        fn_response = f"Error while running {func_name}: {e}"
        log(f" {fn_response}")
    return fn_response