import os
import tempfile
from dotenv import load_dotenv
from langchain_openai.embeddings import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import PyPDFLoader, TextLoader, UnstructuredImageLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import SupabaseVectorStore
from supabase import create_client


def ingest_and_get_retriever(file=None, file_ext=None):
    # os.environ.pop("OPENAI_API_KEY", None)
    load_dotenv()
    openai_key = os.getenv("OPENAI_API_KEY")

    if not openai_key:
        raise RuntimeError("❌ OPENAI_API_KEY não encontrada no ambiente")

    embedding = OpenAIEmbeddings(api_key=openai_key)

    # Caminho seguro e absoluto
    persist_path = os.path.abspath("chroma_db")

    if file:
        file.seek(0)
        suffix = file_ext or ".txt"

        # Cria arquivo temporário com base no conteúdo
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
            tmp_file.write(file.read())
            filepath = tmp_file.name

        # Seleciona loader com base no tipo
        if filepath.endswith(".pdf"):
            loader = PyPDFLoader(filepath)
        elif filepath.endswith((".jpg", ".jpeg", ".png")):
            loader = UnstructuredImageLoader(filepath)
        else:
            loader = TextLoader(filepath)

        docs = loader.load()
        print(f"📄 Documentos carregados: {len(docs)}")

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200)
        chunks = splitter.split_documents(docs)
        print(f"🔖 Chunks gerados: {len(chunks)}")

        vectordb = Chroma.from_documents(
            documents=chunks,
            embedding=embedding,
            persist_directory=persist_path
        )
        vectordb.persist()
    else:
        vectordb = Chroma(persist_directory=persist_path,
                          embedding_function=embedding)

    print(
        f"✅ Vector store carregado com {vectordb._collection.count()} documentos.")
    return vectordb.as_retriever()


def get_retriever_supabase() -> SupabaseVectorStore:
    """
    Retorna um retriever baseado no vector store do Supabase.
    Requer que as variáveis SUPABASE_URL e SUPABASE_KEY estejam definidas no .env.
    """
    #os.environ.pop("OPENAI_API_KEY", None)
    load_dotenv()

    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")

    if not supabase_url or not supabase_key:
        raise ValueError("SUPABASE_URL e SUPABASE_KEY não estão definidas.")

    client = create_client(supabase_url, supabase_key)
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small", api_key=os.getenv("OPENAI_API_KEY"))

    vectorstore = SupabaseVectorStore(
        client=client,
        embedding=embeddings,
        table_name="documents"
    )

    return vectorstore.as_retriever()
