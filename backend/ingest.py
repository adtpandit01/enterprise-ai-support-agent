import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_community.document_loaders import TextLoader
from langchain_community.embeddings import FastEmbedEmbeddings

docs_path = "data/docs"

documents = []

for file in os.listdir(docs_path):
    if file.endswith(".txt"):
        loader = TextLoader(os.path.join(docs_path, file))
        documents.extend(loader.load())

splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(documents)

embeddings = FastEmbedEmbeddings()

db = Chroma.from_documents(
    chunks,
    embedding=embeddings,
    persist_directory="vector_db"
)


print("Documents embedded and stored successfully.")
