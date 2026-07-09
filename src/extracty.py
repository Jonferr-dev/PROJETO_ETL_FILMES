import requests
import json
import pandas as pd

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def mensagem_erro_buscar(dados_json, nome_filme):
    if dados_json.get('Response') == 'False':
        logging.error(f" Erro: O filme '{nome_filme}' não foi encontrado na API. Erro: {dados_json.get('Error')}")
        return None
    
    campos_ausentes = []

    if dados_json.get('BoxOffice') == 'N/A' or not dados_json.get('BoxOffice'):
        campos_ausentes.append('BIlheteria(BoxOffice)')

    if dados_json.get('Released') == 'N/A' or not dados_json.get('Released'):
        campos_ausentes.append('Data de Lançamento(Released)')

    if dados_json.get('Genre') == 'N/A' or not dados_json.get('Genre'):
        campos_ausentes.append('Gênero(Genre)')

    if campos_ausentes:
        campos_str = ", ".join(campos_ausentes)
        logging.warning(f" Atenção: O filme '{nome_filme}' não foi incluido pois possui campos ausentes: {campos_str}")
        return None
    else:
        logging.info(f" Dados de '{nome_filme}' coletados com sucesso!(Completo)")

    return dados_json

def mensagem_erro_conexao(nome_filme, status_code):
    logging.error(f" Erro de conexão ao buscar '{nome_filme}'. Status HTTP: {status_code}")

def salvar_dados_coletados(dados_totais, caminho_arquivo):
    try:
        with open(caminho_arquivo, 'w', encoding='utf-8') as arquivo:
            json.dump(dados_totais, arquivo, indent=4, ensure_ascii=False)
        logging.info(f"\nArquivo '{caminho_arquivo}' criado com sucesso!")
    except Exception as e:
        logging.error(f" Erro ao salvar os dados coletados: {e}")

def buscar_dados_filmes():
    df = pd.read_csv('data/filme_busca.csv')

    dados_totais = []


    for filme in df['lista']:
        url = f"http://www.omdbapi.com/?t={filme}&apikey=a3d3dd1e"
        response = requests.get(url)

        if response.status_code == 200:
            try:
                dados_filme_json = response.json()

                filme_valido = mensagem_erro_buscar(dados_filme_json, filme)
                
                if filme_valido:
                    dados_totais.append(filme_valido)
            except json.JSONDecodeError:
                logging.error(f" Erro: O filme '{filme}' retornou um texto que não é JSON válido.")
        else:
            mensagem_erro_conexao(filme, response.status_code)

    caminho_saida = 'data/dados_dos_filmes_api.json'
    salvar_dados_coletados(dados_totais, caminho_saida)

if __name__ == "__main__":
    buscar_dados_filmes()