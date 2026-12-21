import os
import re

from flask import Flask, jsonify, request
import pandas as pd

from config_perguntas import PERGUNTAS

app = Flask(__name__)


# Libera o acesso do frontend (que roda em outro endereço).
@app.after_request
def liberar_cors(resposta):
    resposta.headers["Access-Control-Allow-Origin"] = "*"
    resposta.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resposta.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return resposta


# Caminhos absolutos (baseados na pasta deste arquivo), para funcionar também no servidor online
PASTA_BASE = os.path.dirname(os.path.abspath(__file__))
PASTA_DADOS = os.path.join(PASTA_BASE, "dados")
CAMINHO_ARQUIVO_ATIVO = os.path.join(PASTA_DADOS, "respostas_ativas.xlsx")
CAMINHO_ARQUIVO_TESTE = os.path.join(PASTA_DADOS, "respostas_teste.csv")


# ---------- Padronização dos textos ----------

def normalizar(valor):
    """Padroniza um texto: tira espaços extras e o '.0' de números lidos como decimais.
    Respostas em branco viram None."""
    if pd.isna(valor):
        return None
    texto = " ".join(str(valor).split())
    if re.fullmatch(r"\d+\.0", texto):
        texto = texto[:-2]
    return texto


def config_normalizada(config):
    """Devolve a config da pergunta com os rótulos padronizados do mesmo jeito que os dados."""
    nova = dict(config)
    if "valores" in config:
        nova["valores"] = {normalizar(k): v for k, v in config["valores"].items()}
    if "classes" in config:
        nova["classes"] = [(normalizar(r), li, ls, pm) for r, li, ls, pm in config["classes"]]
    return nova


# ---------- Leitura dos dados ----------

def carregar_dados():
    # Se já foi feito upload de um arquivo, usamos ele.
    if os.path.exists(CAMINHO_ARQUIVO_ATIVO):
        df = pd.read_excel(CAMINHO_ARQUIVO_ATIVO)
    else:
        # Senão, caímos nos dados de teste (útil enquanto você desenvolve).
        df = pd.read_csv(CAMINHO_ARQUIVO_TESTE)
    df.columns = [normalizar(c) for c in df.columns]
    return df.apply(lambda coluna: coluna.map(normalizar))


# ---------- Upload do arquivo (selecionado na hora, como no exemplo do professor) ----------

@app.route("/api/upload", methods=["POST"])
def upload_arquivo():
    if "arquivo" not in request.files:
        return jsonify({"erro": "Nenhum arquivo enviado. Envie o campo 'arquivo'."}), 400

    arquivo = request.files["arquivo"]
    if arquivo.filename == "":
        return jsonify({"erro": "Nome de arquivo vazio."}), 400

    os.makedirs(PASTA_DADOS, exist_ok=True)
    caminho_temporario = os.path.join(PASTA_DADOS, "_upload_temp.xlsx")
    arquivo.save(caminho_temporario)

    # Valida se o arquivo tem as colunas que o backend espera
    try:
        df = pd.read_excel(caminho_temporario)
    except Exception:
        os.remove(caminho_temporario)
        return jsonify({"erro": "Não foi possível ler o arquivo. Confirme que é um .xlsx válido."}), 400

    esperadas = {normalizar(p): p for p in PERGUNTAS}
    encontradas = {normalizar(c) for c in df.columns}
    faltando = [original for norm, original in esperadas.items() if norm not in encontradas]

    if faltando:
        os.remove(caminho_temporario)
        return jsonify({
            "erro": "O arquivo não tem todas as colunas esperadas pelo dashboard.",
            "colunas_faltando": sorted(faltando),
        }), 400

    # Arquivo válido: vira o arquivo ativo
    os.replace(caminho_temporario, CAMINHO_ARQUIVO_ATIVO)
    return jsonify({"mensagem": "Arquivo recebido com sucesso.", "linhas": len(df)})


# ---------- Frequências (serve para qualquer tipo de pergunta) ----------

def calcular_frequencias(df, coluna, ordem=None):
    """Conta quantas vezes cada resposta aparece.
    Se 'ordem' for passada, as categorias saem nessa ordem (e as que ninguém marcou aparecem com 0).
    Sem 'ordem', saem da mais para a menos frequente."""
    contagem = df[coluna].value_counts()
    total = int(contagem.sum())

    categorias = list(ordem) if ordem is not None else []
    for categoria in contagem.index:          # respostas que não estavam na ordem entram no fim
        if categoria not in categorias:
            categorias.append(categoria)

    resultado = []
    for categoria in categorias:
        absoluta = int(contagem.get(categoria, 0))
        relativa = round(absoluta / total * 100, 2) if total else 0.0
        resultado.append({
            "categoria": categoria,
            "frequencia_absoluta": absoluta,
            "frequencia_relativa": float(relativa),
        })
    return resultado


# ---------- Estatísticas sem intervalo de classe ----------

def estatisticas_sem_classe(df, coluna, mapa_valores):
    valores = df[coluna].map(mapa_valores).dropna()
    if valores.empty:
        return {"media": None, "mediana": None, "moda": None}
    media = float(valores.mean())
    mediana = float(valores.median())
    moda = int(valores.mode()[0])
    return {"media": round(media, 2), "mediana": mediana, "moda": moda}


# ---------- Estatísticas com intervalo de classe ----------

def estatisticas_com_classe(df, coluna, classes):
    freq = df[coluna].value_counts()
    n = int(sum(freq.get(rotulo, 0) for rotulo, li, ls, pm in classes))
    if n == 0:
        return {"media": None, "mediana": None, "moda": None}

    soma_pesada = float(sum(freq.get(rotulo, 0) * pm for rotulo, li, ls, pm in classes))
    media = soma_pesada / n

    acumulada = 0
    mediana = None
    for rotulo, li, ls, pm in classes:
        f = int(freq.get(rotulo, 0))
        if acumulada + f >= n / 2 and mediana is None:
            h = ls - li
            mediana = float(li + ((n / 2 - acumulada) / f) * h) if f != 0 else float(li)
        acumulada += f

    classe_modal = max(classes, key=lambda c: freq.get(c[0], 0))
    idx = classes.index(classe_modal)
    f_mo = int(freq.get(classe_modal[0], 0))
    f_ant = int(freq.get(classes[idx - 1][0], 0)) if idx > 0 else 0
    f_post = int(freq.get(classes[idx + 1][0], 0)) if idx < len(classes) - 1 else 0
    h = classe_modal[2] - classe_modal[1]
    denom = (f_mo - f_ant) + (f_mo - f_post)
    moda = float(classe_modal[1] + ((f_mo - f_ant) / denom) * h) if denom != 0 else float(classe_modal[3])

    return {"media": round(media, 2), "mediana": round(mediana, 2), "moda": round(moda, 2)}


# ---------- Dados prontos para os gráficos ----------

def preparar_dados_categoria(freq_list):
    return {
        "categorias": [f["categoria"] for f in freq_list],
        "absoluto": [f["frequencia_absoluta"] for f in freq_list],
        "percentual": [f["frequencia_relativa"] for f in freq_list],
    }


def preparar_grafico_ponto(df, coluna, mapa_valores):
    valores = df[coluna].map(mapa_valores).dropna()
    contagem = valores.value_counts().sort_index()
    return [{"valor": int(v), "quantidade": int(c)} for v, c in contagem.items()]


def preparar_ogiva(freq_list, classes):
    freq_dict = {f["categoria"]: f["frequencia_absoluta"] for f in freq_list}
    acumulado = 0
    pontos = []
    for rotulo, li, ls, pm in classes:
        acumulado += freq_dict.get(rotulo, 0)
        pontos.append({"limite_superior": ls, "frequencia_acumulada": acumulado})
    return pontos


def preparar_boxplot_discreta(df, coluna, mapa_valores):
    return df[coluna].map(mapa_valores).dropna().tolist()


def preparar_boxplot_classes(df, coluna, classes):
    mapa_pm = {rotulo: pm for rotulo, li, ls, pm in classes}
    return df[coluna].map(mapa_pm).dropna().tolist()


# ---------- Rotas ----------

@app.route("/api/perguntas", methods=["GET"])
def listar_perguntas():
    perguntas = list(PERGUNTAS.keys())
    return jsonify([
        {"numero": i + 1, "pergunta": p, "tipo": PERGUNTAS[p]["tipo"]}
        for i, p in enumerate(perguntas)
    ])


@app.route("/api/pergunta/<int:numero>", methods=["GET"])
def get_pergunta(numero):
    perguntas = list(PERGUNTAS.keys())
    if numero < 1 or numero > len(perguntas):
        return jsonify({"erro": "Pergunta não encontrada"}), 404

    nome_pergunta = perguntas[numero - 1]
    coluna = normalizar(nome_pergunta)
    config = config_normalizada(PERGUNTAS[nome_pergunta])

    df = carregar_dados()
    if coluna not in df.columns:
        return jsonify({"erro": "A coluna desta pergunta não existe no arquivo carregado."}), 400
    df = df.dropna(subset=[coluna])          # ignora respostas em branco desta pergunta
    if df.empty:
        return jsonify({"erro": "Nenhuma resposta registrada para esta pergunta."}), 404

    # Ordem natural das categorias (a mesma da pergunta no questionário)
    ordem = None
    if config["tipo"] == "discreta":
        ordem = sorted(config["valores"], key=config["valores"].get)
    elif config["tipo"] == "classes":
        ordem = [c[0] for c in config["classes"]]

    freq = calcular_frequencias(df, coluna, ordem)

    resposta = {
        "pergunta": nome_pergunta,
        "tipo": config["tipo"],
        "total_respostas": len(df),
        "grafico_categoria": preparar_dados_categoria(freq),
    }

    if config["tipo"] == "discreta":
        resposta["estatisticas"] = estatisticas_sem_classe(df, coluna, config["valores"])
        resposta["grafico_ponto"] = preparar_grafico_ponto(df, coluna, config["valores"])
        resposta["boxplot"] = preparar_boxplot_discreta(df, coluna, config["valores"])

    elif config["tipo"] == "classes":
        resposta["estatisticas"] = estatisticas_com_classe(df, coluna, config["classes"])
        resposta["ogiva"] = preparar_ogiva(freq, config["classes"])
        resposta["boxplot"] = preparar_boxplot_classes(df, coluna, config["classes"])

    return jsonify(resposta)


if __name__ == "__main__":
    app.run(debug=True, port=5000)