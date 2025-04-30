#from langchain.vectorstores import Chroma
from langchain_community.vectorstores import Chroma
#from langchain.embeddings import OpenAIEmbeddings
import os
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from dotenv import load_dotenv

CHROMA_PATH = "../chroma_db"

def setup_vectorstore(documents=None):
    #os.environ.pop("OPENAI_API_KEY", None)
    load_dotenv()
    embedding = OpenAIEmbeddings(api_key=os.getenv("OPENAI_API_KEY"))
    if documents:
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.split_documents(documents)
        db = Chroma.from_documents(chunks, embedding, persist_directory=CHROMA_PATH)
    else:
        db = Chroma(persist_directory=CHROMA_PATH, embedding_function=embedding)
    return db.as_retriever()
