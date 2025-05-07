import os
from repositories.vector_store import get_retriever_supabase
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.tools import Tool
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chains import RetrievalQA
from langchain_experimental.tools import PythonREPLTool
from tools.image_generation_tool import ImageGenerationTool
from tools.chart_generation_tool import gerar_grafico
from tools.analyze_file_base64_tool import AnalyzeFileBase64Tool
from tools.internet_search_tool import pesquisar_internet
from db.memory import load_memory, save_memory
from fastapi.responses import Response
from dotenv import load_dotenv


async def process_question(user_id: str, question: str, base64=None, filename=None):
    #os.environ.pop("OPENAI_API_KEY", None)
    #load_dotenv()
    retriever = None

    llm = ChatOpenAI(
        model="gpt-4o",
        temperature=0.7,
        streaming=False,
        openai_api_key=os.getenv("OPENAI_API_KEY")
    )

    # Etapa 1 – Análise direta se vier arquivo base64
    if base64 and filename:
        extracted_content = AnalyzeFileBase64Tool().run(
            base64_file=base64,
            filename=filename,
            pergunta=question
        )

        question = (
            f"O conteúdo extraído do arquivo `{filename}` foi:\n\n"
            f"{extracted_content}\n\n"
            f"Com base nisso, responda à pergunta original: \"{question}\".\n"
            #f"Se houver dados estruturados, gere um gráfico com a ferramenta 'GerarGrafico' se aplicável."
        )
    else:
        print("Retriever vectorstore no supabase")
        retriever = get_retriever_supabase()
        rag_chain = RetrievalQA.from_chain_type(
            llm=llm,
            retriever=retriever
        )


    tools = [
        Tool(
            name="RelatorioRAG",
            func=rag_chain.run if not base64 else lambda _: "Sem vectorstore neste caso.",
            description="Use esta ferramenta para interpretar documentos do vectorstore se nenhum arquivo foi enviado."
        ),
        Tool(
            name="GerarImagem",
            func=ImageGenerationTool().run,
            description="Gera imagens a partir de descrições."
        ),
        Tool(
            name="PesquisaWeb",
            func=pesquisar_internet,
            description="Pesquise na internet as dúvidas dos usuários."
        ),
        Tool(
            name="GerarGrafico",
            func=gerar_grafico,
            description="Gera gráfico online (QuickChart) ou local (PNG) a partir de JSON."
        ),
        PythonREPLTool(),
    ]

    memory = await load_memory(user_id)

    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "Você é um assistente especialista em gerar gráficos e relatórios com base dos documentos.\n"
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
