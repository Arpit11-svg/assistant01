from datetime import datetime

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


TOOLS =[
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns the current date and time in the format YYYY-MM-DD HH:MM:SS.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }
]

FUNCTION_NAME_TO_FUNCTION_MAPPING = {
    "get_current_time": get_current_time
}
# becuase we get function/tool name in string format from LLM response, to run actual function/tool we nned actaul function, so we defined a mapping of function name to actual function.