from openai import OpenAI
# OpenAI provides an SDK (Software Development Kit) that makes communicating with AI APIs easier. similiar like axios in backend.
from dotenv import load_dotenv
import os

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
        messages=messages
    )

    assistant_reply = response.choices[0].message.content
    
    print(f"Assistant: {assistant_reply}\n")

    messages.append({"role": "assistant", "content": assistant_reply})
    