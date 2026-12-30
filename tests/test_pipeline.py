import logging

import pandas as pd
import pytest
import requests
from sqlalchemy import create_engine

import extract
import main
from load import carregar_dados, criar_engine
from transform import dinheiro_formatado, transformar_dados

FILME = {
    "Title": "Inception",
    "Year": "2010",
    "Released": "16 Jul 2010",
    "Genre": "Action, Sci-Fi",
    "Director": "Christopher Nolan",
    "BoxOffice": "$292,587,330",
    "Response": "True",
}


class RespostaFalsa:
    def __init__(self, dados, status_code=200):
        self.dados = dados
        self.status_code = status_code

    def json(self):
        return self.dados


def usar_resposta(monkeypatch, dados, status_code=200):
    monkeypatch.setattr(extract.requests, "get", lambda *a, **k: RespostaFalsa(dados, status_code))


@pytest.fixture
def arquivos(tmp_path, monkeypatch):
    monkeypatch.setenv("API_KEY", "chave-de-teste")
    lista = tmp_path / "lista.csv"
    lista.write_text("lista\nInception\n", encoding="utf-8")
    return lista, tmp_path / "saida.json"


def test_dinheiro_formatado():
    assert dinheiro_formatado("$292,587,330") == 292587330
    assert dinheiro_formatado("N/A") == 0


def test_transformar_dados():
    linha = transformar_dados(pd.DataFrame([FILME])).iloc[0].to_dict()
    assert linha == {
        "Filmes_Nome": "Inception",
        "Data_Lancamento": "16/07/2010",
        "Genero": "Action, Sci-Fi",
        "Diretor": "Christopher Nolan",
        "Bilheteria_Dollar": 292587330,
    }


@pytest.mark.parametrize("campo", extract.CAMPOS_OBRIGATORIOS)
def test_filme_incompleto_e_descartado(campo):
    assert extract.validar_filme({**FILME, campo: "N/A"}, "Inception") is None


def test_extracao_salva_o_arquivo(arquivos, monkeypatch):
    usar_resposta(monkeypatch, FILME)
    assert extract.buscar_dados_filmes(*arquivos) == [FILME]
    assert arquivos[1].exists()


def test_extracao_sem_chave_falha(arquivos, monkeypatch):
    monkeypatch.delenv("API_KEY")
    with pytest.raises(RuntimeError, match="API_KEY"):
        extract.buscar_dados_filmes(*arquivos)


def test_chave_recusada_interrompe(arquivos, monkeypatch):
    usar_resposta(monkeypatch, {}, 401)
    with pytest.raises(RuntimeError, match="401"):
        extract.buscar_dados_filmes(*arquivos)


def test_nenhum_filme_cancela_a_carga(arquivos, monkeypatch):
    usar_resposta(monkeypatch, {"Response": "False", "Error": "Movie not found!"})
    with pytest.raises(RuntimeError, match="Nenhum filme"):
        extract.buscar_dados_filmes(*arquivos)
    assert not arquivos[1].exists()


def test_chave_nao_aparece_no_log(monkeypatch, caplog):
    def falhar(*args, **kwargs):
        raise requests.ConnectionError("https://www.omdbapi.com/?apikey=chave-secreta")

    monkeypatch.setattr(extract.requests, "get", falhar)
    with caplog.at_level(logging.DEBUG):
        assert extract.buscar_filme("Inception", "chave-secreta") is None
    assert "chave-secreta" not in caplog.text


def test_senha_com_caracteres_especiais(monkeypatch):
    monkeypatch.setenv("DB_PASSWORD", "a@b#c:d")
    assert criar_engine().url.password == "a@b#c:d"


def test_pipeline_completo_sem_duplicar(monkeypatch):
    engine = create_engine("sqlite://")
    monkeypatch.setattr(main, "criar_engine", lambda: engine)
    monkeypatch.setattr(main, "buscar_dados_filmes", lambda: [FILME])
    main.executar_pipeline()
    main.executar_pipeline()
    assert len(pd.read_sql("SELECT * FROM tb_filmes", engine)) == 1
