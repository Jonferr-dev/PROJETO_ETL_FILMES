import logging
import sys

import pandas as pd

from extract import buscar_dados_filmes
from load import carregar_dados, criar_engine
from transform import transformar_dados

logger = logging.getLogger(__name__)


def executar_pipeline():
    engine = criar_engine()
    filmes = buscar_dados_filmes()
    df_tratado = transformar_dados(pd.DataFrame(filmes))
    carregar_dados(df_tratado, engine)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    try:
        executar_pipeline()
    except Exception as erro:
        logger.error(f"O pipeline falhou: {erro}")
        sys.exit(1)
    logger.info("Pipeline executado com sucesso!")
