import logging
import os

from sqlalchemy import URL, create_engine

logger = logging.getLogger(__name__)

NOME_TABELA = "tb_filmes"


def criar_engine():
    senha = os.getenv("DB_PASSWORD")
    if not senha:
        raise RuntimeError("A variável de ambiente DB_PASSWORD não está definida. Veja o arquivo .env.example.")

    # URL.create trata caracteres especiais da senha (como @, # e :).
    return create_engine(
        URL.create(
            "postgresql+psycopg2",
            username=os.getenv("DB_USER", "postgres"),
            password=senha,
            host=os.getenv("DB_HOST", "banco-cinema"),
            port=int(os.getenv("DB_PORT", "5432")),
            database=os.getenv("DB_NAME", "DADOS_CINEMA_DB"),
        )
    )


def carregar_dados(df, engine):
    df.to_sql(name=NOME_TABELA, con=engine, if_exists="replace", index=False)
    logger.info(f"{len(df)} filmes carregados na tabela '{NOME_TABELA}'.")
