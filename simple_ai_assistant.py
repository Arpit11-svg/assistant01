from openai import OpenAI
# OpenAI provides an SDK (Software Development Kit) that makes communicating with AI APIs easier. similiar like axios in backend.

client = OpenAI(
    base_url="http://127.0.0.1:11434/v1",
    api_key="dummy_KEY"
)

question = input("Ask with AI: ")

response = client.chat.completions.create(
    model="qwen3:1.7b",
    messages=[
        {
            "role": "user", 
            "content": question
        }
    ]
)

print("LLM Scores")
print(response)