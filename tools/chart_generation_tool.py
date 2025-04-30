import matplotlib
matplotlib.use('Agg')

import os, uuid, json, matplotlib.pyplot as plt
from typing import Optional
from langchain.tools import tool

@tool(description=(
    "Gera um gráfico. Passe **UM** argumento contendo um JSON com:\n"
    "  tipo   – barras | pizza | linha | área | dispersão\n"
    "  titulo – título do gráfico\n"
    "  dados  – dicionário {'rótulo': valor}\n"
    "  eixo_x – opcional\n"
    "  eixo_y – opcional\n"
    "  modo   – 'online' p/ QuickChart (default) ou 'local' p/ PNG no servidor"
))
def gerar_grafico(config_json: str) -> str:
    """
    Exemplo de chamada pelo agente:

    gerar_grafico({
      "tipo":"barras",
      "titulo":"Progresso mensal",
      "dados":{"Jan":10,"Fev":20,"Mar":30},
      "eixo_x":"Mês","eixo_y":"Toneladas",
      "modo":"online"
    })
    """
    # ---------- 1. tentar ler o JSON ----------
    try:
        cfg = json.loads(config_json) if isinstance(config_json, str) else config_json
    except Exception as e:
        return f"❌ JSON inválido: {e}"

    # ---------- 2. validar o mínimo ----------
    tipo   = cfg.get("tipo", "").lower()
    titulo = cfg.get("titulo")
    dados  = cfg.get("dados")
    eixo_x = cfg.get("eixo_x")
    eixo_y = cfg.get("eixo_y")
    modo   = cfg.get("modo", "online")

    if not all([tipo, titulo, dados]):
        return "❌ Campos obrigatórios ausentes: 'tipo', 'titulo' e 'dados'."

    # ---------- 3. decidir online ou local ----------
    if modo == "local":
        return _grafico_local(tipo, titulo, dados, eixo_x, eixo_y)
    else:
        return _grafico_online(tipo, titulo, dados)

# ===== helpers =====
def _grafico_online(tipo, titulo, dados):
    import urllib.parse

    tipo_chart = {
        "barras": "bar",
        "pizza": "pie",
        "linha": "line",
        "área": "line",
        "dispersão": "scatter"
    }.get(tipo)

    if not tipo_chart:
        return f"❌ Tipo '{tipo}' não suportado."

    # Detectar se dados é lista de listas [x, y]
    if isinstance(dados, list) and len(dados) == 2 and all(isinstance(x, list) for x in dados):
        labels = dados[0]
        values = dados[1]
    elif isinstance(dados, dict):
        labels = list(dados.keys())
        values = list(dados.values())
    else:
        return "❌ Formato de 'dados' inválido: deve ser dict ou par de listas [x, y]."

    cfg = {
        "type": tipo_chart,
        "data": {
            "labels": labels,
            "datasets": [{
                "label": titulo,
                "data": values,
                "fill": (tipo == "área")
            }]
        },
        "options": {
            "title": {
                "display": True,
                "text": titulo
            }
        }
    }

    url = "https://quickchart.io/chart?c=" + urllib.parse.quote(json.dumps(cfg))
    return f"📊 **Gráfico online**\n\n![graf]({url})\n\n🔗 {url}"


def _grafico_local(tipo, titulo, dados, eixo_x, eixo_y):
    output = "./static/graficos"; os.makedirs(output, exist_ok=True)
    fname  = f"graf_{uuid.uuid4().hex}.png"
    path   = os.path.join(output, fname)

    plt.figure()
    if   tipo=="barras":     plt.bar(dados.keys(), dados.values())
    elif tipo=="pizza":      plt.pie(dados.values(), labels=dados.keys(), autopct='%1.1f%%')
    elif tipo=="linha":      plt.plot(dados.keys(), dados.values(), marker='o')
    elif tipo=="área":       plt.fill_between(range(len(dados)), list(dados.values()), alpha=.4); plt.plot(dados.keys(), dados.values())
    elif tipo=="dispersão":  plt.scatter(range(len(dados)), list(dados.values())); plt.xticks(range(len(dados)), dados.keys())
    else: return f"❌ Tipo '{tipo}' não suportado localmente."
    plt.title(titulo)
    if eixo_x: plt.xlabel(eixo_x)
    if eixo_y: plt.ylabel(eixo_y)
    plt.tight_layout(); plt.savefig(path); plt.close()

    base = os.getenv("BASE_URL","http://127.0.0.1:8000")
    url  = f"{base}/static/graficos/{fname}"
    return f"📊 **Gráfico local**\n\n![graf]({url})\n\n🔗 {url}"