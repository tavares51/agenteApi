from langchain.tools import tool
#from langchain_community.tools.ddg_search import DuckDuckGoSearchRun
from langchain_community.utilities import DuckDuckGoSearchAPIWrapper

@tool
def pesquisar_internet(query: str) -> str:
    """
    Pesquisa na internet usando DuckDuckGo e retorna resumos dos principais resultados encontrados.
    Utilize esta ferramenta apenas se não encontrar informações no documento.
    """
    search = DuckDuckGoSearchAPIWrapper()
    results = search.run(query)
    return results
