import os
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

load_dotenv()

api_key = os.getenv("HF_API_KEY")

client = InferenceClient(
    model="mistralai/Mistral-7B-Instruct-v0.2",
    token=api_key
)

messages = [
    {
        "role": "user",
        "content": "You are a customer support agent. Say hello."
    }
]

response = client.chat_completion(
    messages=messages,
    max_tokens=100
)

print(response.choices[0].message.content)
