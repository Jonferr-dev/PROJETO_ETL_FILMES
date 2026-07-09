import pandas as pd

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

df_bruto = pd.read_json('data/dados_dos_filmes_api.json')

def dinheiro_formatado(valor):
    if pd.isna(valor) or valor == 'N/A':
        return 0

    valor_limpo = str(valor).replace('$', '').replace(',', '')
    return int(valor_limpo)

def remover_aspas(caracteres):
    if isinstance(caracteres, str):
        return caracteres.replace('"', '')
    return caracteres

def transformar_dados(df):

    logging.info("Iniciando transformação de dados...")

    df_limpo = df.copy()
    colunas_para_remover = ['Rated', 'Runtime', 'Type', 'DVD', 'Production', 'Website', 'Response', 'Year','Language','Writer','Actors','Plot','Country',
                            'Awards','Poster','Ratings','Metascore','imdbRating','imdbVotes','imdbID']
    df_limpo = df_limpo.drop(columns=colunas_para_remover, errors = 'ignore')

    logging.info(f"Colunas {colunas_para_remover} removidas com sucesso!")

    if 'BoxOffice' in df_limpo.columns:
        df_limpo['BoxOffice'] = df_limpo['BoxOffice'].apply(dinheiro_formatado)
        logging.info("Coluna 'BoxOffice' formatada com sucesso!")

    if 'Genre' in df_limpo.columns:
        df_limpo['Genre'] = df_limpo['Genre'].apply(remover_aspas)
        logging.info("Coluna 'Genre' formatada com sucesso!")

    if 'Released' in df_limpo.columns:
        datas_convertidas = pd.to_datetime(df_limpo['Released'], errors='coerce')
        df_limpo['Released'] = datas_convertidas.dt.strftime('%d/%m/%Y')
        logging.info("Coluna 'Released' formatada com sucesso!")

    colunas_novas = {
    'Title': 'Filmes_Nome',
    'Director': 'Diretor',
    'Released': 'Data_Lancamento',
    'Genre': 'Genero',
    'BoxOffice': 'Bilheteria_Dollar', 
    }
    df_limpo = df_limpo.rename(columns=colunas_novas)
    logging.info("Colunas renomeadas com sucesso!")


    logging.info("Dados formatados com sucesso!")
    return df_limpo

if __name__ == "__main__":
    transformar_dados(df_bruto)
