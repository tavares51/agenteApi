
import matplotlib.pyplot as plt
import io
import base64

def gerar_grafico_base64() -> str:
    etapas = ['Planejamento', 'Execução', 'Revisão']
    progresso = [30, 60, 10]

    fig, ax = plt.subplots()
    ax.bar(etapas, progresso)
    ax.set_ylabel('Progresso (%)')
    ax.set_title('Cronograma de Planura (exemplo)')

    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    plt.close(fig)
    buf.seek(0)

    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    return img_base64

def gerar_relatorio_markdown_com_grafico():
    imagem = gerar_grafico_base64()

    markdown = f"""# Relatório de Cronograma de Planura

        Aqui está um gráfico representativo do cronograma de planura com dados fictícios:

        ![Cronograma de Planura](data:image/png;base64,{imagem})

        O gráfico acima mostra três etapas principais com seus respectivos progressos: **Planejamento**, **Execução** e **Revisão**. Esses dados são apenas demonstrativos e seriam ajustados de acordo com o cronograma real do projeto.
        """
    return markdown
