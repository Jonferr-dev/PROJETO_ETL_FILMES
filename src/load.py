import os
import pandas as pd
from sqlalchemy import create_engine
from transform import transformar_dados
from urllib.parse import quote_plus


import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def executar_carregamento():
    try:
        logging.info("Iniciando carregamento para o Banco de Dados...")
        
        df_bruto = pd.read_json('data/dados_dos_filmes_api.json')
        df_tratado = transformar_dados(df_bruto)

        db_user = os.getenv('DB_USER', 'postgres')
        db_password = os.getenv('DB_PASSWORD')
        db_host = os.getenv('DB_HOST', 'banco-cinema')
        db_port = os.getenv('DB_PORT', '5432')
        db_name = os.getenv('DB_NAME', 'DADOS_CINEMA_DB')
        
        if not db_password:
            logging.error("A variável de ambiente DB_PASSWORD não está definida. Defina-a antes de executar o script.")
            return
        
        DB_PASSWORD_ENCODED = quote_plus(db_password)
        URL_CONEXAO = f"postgresql://{db_user}:{DB_PASSWORD_ENCODED}@{db_host}:{db_port}/{db_name}"
        engine = create_engine(URL_CONEXAO)
        
        df_tratado.to_sql(name='tb_filmes', con=engine, if_exists='replace', index=False)
        
        logging.info("Pipeline executada com sucesso! Dados armazenados no banco DADOS_CINEMA_DB")

    except Exception as e:
        logging.error(f"Erro ao conectar ou carregar dados no banco: {e}")

if __name__ == "__main__":
    executar_carregamento()