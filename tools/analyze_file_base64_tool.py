import tempfile
import base64
from dotenv import load_dotenv
from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders.excel import UnstructuredExcelLoader
from langchain_community.document_loaders import (
    PyPDFLoader, TextLoader, CSVLoader, Docx2txtLoader
)
from pydantic import BaseModel
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"


class AnalyzeFileInput(BaseModel):
    base64_file: str
    filename: str
    pergunta: str


def save_base64_to_tempfile(base64_str: str, filename: str) -> str:
    ext = os.path.splitext(filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp_file:
        tmp_file.write(base64.b64decode(base64_str))
        return tmp_file.name


def load_supported_file(filepath: str):
    ext = filepath.lower().split(".")[-1]
    if ext == "pdf":
        return PyPDFLoader(filepath).load()
    elif ext == "txt":
        return TextLoader(filepath).load()
    elif ext == "csv":
        return CSVLoader(filepath).load()
    elif ext == "docx":
        return Docx2txtLoader(filepath).load()
    elif ext in ["xls", "xlsx"]:
        return UnstructuredExcelLoader(filepath).load()
    else:
        raise ValueError(f"Extensão de arquivo '{ext}' não suportada.")


class AnalyzeFileBase64Tool:
    def run(self, base64_file: str, filename: str, pergunta: str) -> str:
        load_dotenv()
        temp_path = save_base64_to_tempfile(base64_file, filename)
        try:
            docs = load_supported_file(temp_path)

            vectorstore = FAISS.from_documents(docs, OpenAIEmbeddings(api_key=os.getenv("OPENAI_API_KEY")))
            
            llm = ChatOpenAI(model="gpt-4o", temperature=0.7, openai_api_key=os.getenv("OPENAI_API_KEY"))

            chain = RetrievalQA.from_chain_type(
                llm=llm,
                retriever=vectorstore.as_retriever()
            )

            response = chain.invoke(pergunta)
            MAX_CHARACTERS_GPT4O = 100_000
            if isinstance(response, str):
                return response[:MAX_CHARACTERS_GPT4O]
            elif isinstance(response, dict) and "result" in response:
                return str(response["result"])[:MAX_CHARACTERS_GPT4O]
            else:
                return str(response)[:MAX_CHARACTERS_GPT4O]

        except Exception as e:
            return f"Erro ao analisar o arquivo: {str(e)}"

        finally:
            os.remove(temp_path)