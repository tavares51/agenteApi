from langchain.prompts import PromptTemplate

def get_prompt():
    template = """Gere um relatório estruturado com base nos documentos fornecidos.
Inclua seções como: Introdução, Análise, Tabelas, Gráficos, Conclusão.

Contexto:
{context}

Pergunta:
{question}

Relatório:
"""
    return PromptTemplate(template=template, input_variables=["context", "question"])
