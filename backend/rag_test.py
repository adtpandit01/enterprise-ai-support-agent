import os
from dotenv import load_dotenv
from huggingface_hub import InferenceClient
from langchain_chroma import Chroma
from langchain_community.embeddings import FastEmbedEmbeddings

load_dotenv()

HF_API_KEY = os.getenv("HF_API_KEY")

embeddings = FastEmbedEmbeddings()

db = Chroma(
    persist_directory="vector_db",
    embedding_function=embeddings
)

retriever = db.as_retriever(search_kwargs={"k": 2})

client = InferenceClient(
    model="mistralai/Mistral-7B-Instruct-v0.2",
    token=HF_API_KEY
)

question = "How many days does refund take?"

docs = retriever.invoke(question)

context = "\n\n".join([d.page_content for d in docs])

prompt = f"""
You are a customer support AI agent.

Answer ONLY using the context below.

Context:
{context}

Question:
{question}
"""

messages = [{"role": "user", "content": prompt}]

response = client.chat_completion(
    messages=messages,
    max_tokens=200
)

print("\n--- Retrieved Context ---\n")
print(context)

print("\n--- AI Answer ---\n")
print(response.choices[0].message.content)
