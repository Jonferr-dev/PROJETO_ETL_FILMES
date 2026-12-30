import json
import logging
import os

import pandas as pd
import requests

logger = logging.getLogger(__name__)

URL_API = "https://www.omdbapi.com/"
CAMINHO_LISTA = "data/filme_busca.csv"
CAMINHO_SAIDA = "data/dados_dos_filmes_api.json"
CAMPOS_OBRIGATORIOS = ["BoxOffice", "Released", "Genre"]


def validar_filme(dados_json, nome_filme):
    """Devolve os dados do filme, ou None se ele não existir ou estiver incompleto."""
    if dados_json.get("Response") == "False":
        logger.error(f"O filme '{nome_filme}' não foi encontrado. Erro: {dados_json.get('Error')}")
        return None

    campos_ausentes = [campo for campo in CAMPOS_OBRIGATORIOS if dados_json.get(campo) in (None, "", "N/A")]
    if campos_ausentes:
        logger.warning(f"O filme '{nome_filme}' não foi incluído. Campos ausentes: {', '.join(campos_ausentes)}")
        return None

    logger.info(f"Dados de '{nome_filme}' coletados com sucesso!")
    return dados_json


def buscar_filme(nome_filme, api_key):
    try:
        resposta = requests.get(URL_API, params={"t": nome_filme, "apikey": api_key}, timeout=10)
    except requests.RequestException as erro:
        # A mensagem completa do erro inclui a URL com a chave, por isso só o tipo vai para o log.
        logger.error(f"Falha de conexão ao buscar '{nome_filme}': {type(erro).__name__}")
        return None

    if resposta.status_code == 401:
        raise RuntimeError("A OMDb recusou a requisição (401): chave inválida ou limite diário atingido.")
    if resposta.status_code != 200:
        logger.error(f"Erro ao buscar '{nome_filme}'. Status HTTP: {resposta.status_code}")
        return None

    try:
        return validar_filme(resposta.json(), nome_filme)
    except requests.exceptions.JSONDecodeError:
        logger.error(f"O filme '{nome_filme}' retornou um texto que não é JSON válido.")
        return None


def buscar_dados_filmes(caminho_lista=CAMINHO_LISTA, caminho_saida=CAMINHO_SAIDA):
    api_key = os.getenv("API_KEY")
    if not api_key:
        raise RuntimeError("A variável de ambiente API_KEY não está definida. Veja o arquivo .env.example.")

    nomes = pd.read_csv(caminho_lista)["lista"]
    filmes = [filme for nome in nomes if (filme := buscar_filme(nome, api_key))]

    # Sem esta verificação, uma falha geral da API substituiria a tabela por uma vazia.
    if not filmes:
        raise RuntimeError("Nenhum filme foi coletado. A carga foi cancelada.")

    with open(caminho_saida, "w", encoding="utf-8") as arquivo:
        json.dump(filmes, arquivo, indent=4, ensure_ascii=False)

    logger.info(f"{len(filmes)} de {len(nomes)} filmes salvos em '{caminho_saida}'.")
    return filmes
