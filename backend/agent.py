import os
from typing import TypedDict
from dotenv import load_dotenv
from huggingface_hub import InferenceClient
from langgraph.graph import StateGraph
from langchain_chroma import Chroma
from langchain_community.embeddings import FastEmbedEmbeddings

load_dotenv()

HF_API_KEY = os.getenv("HF_API_KEY")

# ------------------------
# Load Vector DB + LLM
# ------------------------

embeddings = FastEmbedEmbeddings()

db = Chroma(
    persist_directory="vector_db",
    embedding_function=embeddings
)

retriever = db.as_retriever(search_kwargs={"k": 2})

llm = InferenceClient(
    model="mistralai/Mistral-7B-Instruct-v0.2",
    token=HF_API_KEY
)

# ------------------------
# Agent State
# ------------------------

class AgentState(TypedDict):
    question: str
    intent: str
    answer: str

# ------------------------
# Intent Classifier
# ------------------------

def classify_intent(state: AgentState):
    q = state["question"].lower()

    if "refund" in q or "shipping" in q:
        intent = "faq"
    elif "angry" in q or "complaint" in q:
        intent = "complaint"
    elif "account" in q or "password" in q:
        intent = "account"
    else:
        intent = "faq"

    return {"intent": intent}

# ------------------------
# FAQ = RAG + LLM
# ------------------------

def faq_handler(state: AgentState):
    question = state["question"]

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

    response = llm.chat_completion(
        messages=[{"role": "user", "content": prompt}],
        max_tokens=200
    )

    return {"answer": response.choices[0].message.content}

# ------------------------
# Complaint Handler
# ------------------------

def complaint_handler(state: AgentState):
    return {"answer": "Sorry for inconvenience. A support ticket has been created."}

# ------------------------
# Account Handler
# ------------------------

def account_handler(state: AgentState):
    return {"answer": "Please reset password using Forgot Password or contact support."}

# ------------------------
# Router
# ------------------------

def router(state: AgentState):
    return state["intent"]

# ------------------------
# Build Graph
# ------------------------

builder = StateGraph(AgentState)

builder.add_node("classify", classify_intent)
builder.add_node("faq", faq_handler)
builder.add_node("complaint", complaint_handler)
builder.add_node("account", account_handler)

builder.set_entry_point("classify")

builder.add_conditional_edges(
    "classify",
    router,
    {
        "faq": "faq",
        "complaint": "complaint",
        "account": "account",
    },
)

builder.set_finish_point("faq")
builder.set_finish_point("complaint")
builder.set_finish_point("account")

agent = builder.compile()
