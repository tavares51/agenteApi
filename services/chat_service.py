import asyncio
import os
from utils.streaming import AsyncMarkdownCallbackHandler
from repositories.vector_store import ingest_and_get_retriever
from fastapi.responses import StreamingResponse
# from langchain_community.chat_models import ChatOpenAI
from langchain_openai import ChatOpenAI
from langchain.agents import initialize_agent, AgentType, AgentExecutor, create_openai_functions_agent
from langchain.tools import Tool
from langchain.memory import ConversationBufferMemory
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chains import RetrievalQA
from utils.prompt import getPrompt
from langchain_experimental.tools import PythonREPLTool 
from tools.image_generation_tool import ImageGenerationTool
from tools.interpret_image_tool import InterpretarImagemTool
from tools.chart_generation_tool import gerar_grafico
from tools.internet_search_tool import pesquisar_internet
from db.memory import load_memory, save_memory
from fastapi.responses import Response
from dotenv import load_dotenv


async def sse_stream(generator):
    async for chunk in generator:
        yield f"data: {chunk}\n\n"


async def process_question(user_id: str, question: str, file=None, file_ext=".pdf", filename = None):
    load_dotenv()
    retriever = ingest_and_get_retriever(file, file_ext)
    
    if filename:
        question = f"{question}\n\n(Considere o documento {filename} enviado como base para a resposta.)"

    callback = AsyncMarkdownCallbackHandler()

    llm = ChatOpenAI(
        model="gpt-4o",
        temperature=0.75,
        streaming=False,
        # callbacks=[callback],
        openai_api_key=os.getenv("OPENAI_API_KEY")
    )

    rag_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        chain_type="stuff",
        chain_type_kwargs={"prompt": getPrompt()}
    )

    tools = [
        Tool(
            name="RelatorioRAG",
            func=rag_chain.run,
            description="Use esta ferramenta para interpretar documentos."
        ),
        PythonREPLTool(),
        #Tool(
        #    name="InterpretarImagem",
        #    func=InterpretarImagemTool().run,
        #    description="Interpreta imagens usando OCR."
        #),
        Tool(
            name="GerarImagem",
            func=ImageGenerationTool().run,
            description="Gera imagens a partir de descrições."
        ),
        Tool(name="PesquisaWeb", func=pesquisar_internet,
             description="Pesquise na internet as dúvidas dos usuários."),
        Tool(name="GerarGrafico", func=gerar_grafico,
             description="Gera gráfico online (QuickChart) ou local (PNG) a partir de JSON.")
    ]

    # memory = ConversationBufferMemory(
    #    memory_key="chat_history",
    #    return_messages=True
    # )

    memory = await load_memory(user_id)

    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "Você é um assistente especialista em gerar gráficos e relatórios.\n"
            "Regras para gráficos:\n"
            "- Use 'GerarGraficoOnline' para gerar gráficos rápidos e públicos.\n"
            "- Use 'GerarGraficoLocal' se for necessário salvar o gráfico no servidor.\n"
            "- Sempre envie:\n"
            "  * 'tipo' (barras, pizza, linha, área, dispersão)\n"
            "  * 'titulo' (texto)\n"
            "  * 'dados' (dicionário)\n"
            "  * 'eixo_x' e 'eixo_y' (opcional)\n"
            "- Se não houver dados estruturados, explique sem tentar gerar gráfico.\n"
            "- Sempre responda em **português** e utilize **Markdown**.\n"
        )),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_openai_functions_agent(llm=llm, tools=tools, prompt=prompt)

    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        memory=memory,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=8,
    )

    result = await agent_executor.ainvoke({"input": question})
    await save_memory(user_id, memory)

    # return StreamingResponse(callback.stream(), media_type="text/markdown")
    return Response(content=result["output"], media_type="text/markdown")
