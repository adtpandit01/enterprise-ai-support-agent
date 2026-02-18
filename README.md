# Enterprise AI Support Agent 🤖

Full-stack Agentic RAG-based Customer Support AI built with FastAPI, Streamlit, LangGraph, and HuggingFace.

## Features

- JWT Authentication (Register/Login)
- Agentic AI using LangGraph
- Retrieval Augmented Generation (RAG)
- Chroma Vector Database
- HuggingFace Cloud LLM (Mistral)
- Streamlit Chat UI
- Secure Backend APIs

## Tech Stack

Frontend:
- Streamlit

Backend:
- FastAPI
- LangGraph
- LangChain
- ChromaDB
- FastEmbed
- HuggingFace Inference API

## Architecture

User → Streamlit → FastAPI → LangGraph Agent → RAG → LLM → Response

## Setup

### Clone

```bash
git clone YOUR_REPO_URL
cd enterprise-ai-support-agent
