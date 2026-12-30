# Pipeline ETL - Dados de Cinema (OMDb API)

Este projeto consiste em um pipeline de dados robusto de ponta a ponta (ETL) que extrai informações de filmes da **OMDb API**, realiza a limpeza e estruturação dos dados usando **Python (Pandas)** e faz o carregamento automatizado em um banco de dados relacional **PostgreSQL**. Todo o ecossistema é orquestrado e isolado utilizando **Docker** e **Docker Compose**.

---

## Arquitetura do Projeto

![Arquitetura da pipeline ETL](assets/Arquitetura_ETL.png)

O fluxo dos dados segue a arquitetura:

1. **Source:** Requisições (`Request/Response`) enviadas para a OMDb API de forma segura.
2. **Extract:** Coleta dos dados brutos em formato JSON, a partir da busca por **nome do filme** (a API por si só retorna os dados com base no ID, então a busca no `filme_busca.csv` foi adaptada para funcionar a partir do nome do filme).
3. **Transform:** Limpeza de strings, conversão de tipos de dados (como a coluna `BoxOffice`) e remoção de colunas desnecessárias usando Pandas.
4. **Load:** Carga e persistência dos dados tratados no PostgreSQL.
5. **Analytics:** Disponibilização dos dados estruturados para consumo em ferramentas como Power BI e Excel.

---

## Tecnologias Utilizadas

- **Python 3.11**
- **Pandas** - tratamento e transformação dos dados
- **SQLAlchemy** + **psycopg2-binary** - conexão e carga no PostgreSQL
- **Requests** - consumo da API
- **pytest** - testes automatizados
- **PostgreSQL 16** - banco de dados relacional
- **Docker** e **Docker Compose** - orquestração e isolamento do ambiente
- **OMDb API** - fonte dos dados de filmes

---

## Estrutura do Projeto

```
PROJETO_ETL_FILMES/
├── data/
│   ├── dados_dos_filmes_api.json     # Dados brutos (gerado na execução, não versionado)
│   └── filme_busca.csv               # Lista de filmes a serem buscados (por nome)
├── src/
│   ├── extract.py                    # Extração dos dados via OMDb API
│   ├── transform.py                  # Limpeza e tratamento dos dados
│   ├── load.py                       # Carga dos dados no PostgreSQL
│   └── main.py                       # Executa extract → transform → load
├── tests/                            # Testes automatizados
├── .env                              # Variáveis de ambiente (não versionado)
├── .env.example                      # Modelo do arquivo .env
├── .dockerignore
├── .gitignore
├── docker-compose.yml
├── dockerfile
├── requirements.txt
├── requirements-dev.txt              # Dependências para rodar os testes
└── README.md
```

---

## Pré-requisitos

Antes de rodar o projeto, você precisa ter instalado na sua máquina:

- **Docker Desktop** (Windows/Mac) ou **Docker Engine + Docker Compose** (Linux) — [instruções oficiais aqui](https://docs.docker.com/get-docker/)
- **Git** (para clonar o repositório)
- Uma chave de API gratuita da OMDb, obtida em: https://www.omdbapi.com/apikey.aspx

---

## Como Executar o Projeto

### 1. Clone o repositório

```bash
git clone https://github.com/Jonferr-dev/PROJETO_ETL_FILMES.git
cd PROJETO_ETL_FILMES
```

### 2. Crie o arquivo `.env` na raiz do projeto

Esse arquivo **não vem no repositório** (está no `.gitignore` por segurança) e precisa ser criado a partir do modelo `.env.example`, com as seguintes variáveis:

```env
API_KEY=sua_chave_da_omdb_api
DB_HOST=banco-cinema
DB_NAME=DADOS_CINEMA_DB
DB_USER=postgres
DB_PASSWORD=sua_senha_aqui
DB_PORT=5432
```

> **Atenção:** se sua senha tiver caracteres especiais (como `@`, `#`, `:`), não se preocupe — o código já trata isso automaticamente com `URL.create`, do SQLAlchemy, na hora de montar a conexão com o banco. Basta colocar a senha normalmente no `.env`, sem nenhuma codificação manual.

### 3. Suba o ambiente com Docker Compose

Com o Docker Desktop aberto (ou o serviço Docker rodando, no caso de Linux), execute na raiz do projeto:

```bash
docker compose up --build
```

Esse comando vai:
- Subir o container do PostgreSQL (`banco-cinema`) e aguardar ele ficar saudável (healthcheck).
- Buildar a imagem do pipeline ETL (`pipeline-etl`) e executar automaticamente o `main.py`, que roda toda a cadeia extract → transform → load.

Se tudo ocorrer certo, você verá no log do terminal a mensagem:
```
Pipeline executado com sucesso!
```

### 4. (Opcional) Verificar os dados no banco

Para conferir se os dados foram carregados corretamente:

```bash
docker exec -it dados-cinema psql -U postgres -d DADOS_CINEMA_DB -c "SELECT COUNT(*) FROM tb_filmes;"
```

### 5. Encerrar o ambiente

```bash
docker compose down
```

Se quiser remover também os dados persistidos no banco (recomeçar do zero):

```bash
docker compose down -v
```

---

## Testes

Os testes não precisam de Docker, banco ou chave de API:

```bash
pip install -r requirements-dev.txt
pytest
```

---

## Observações

- A busca dos filmes é feita a partir do arquivo `data/filme_busca.csv`, que contém os **nomes dos filmes** a serem consultados na API — e não os IDs, já que a API retorna os dados com base no nome informado na requisição.
- Os dados do banco ficam persistidos em um volume Docker (`dados_postgres`), então eles não são perdidos ao reiniciar os containers (apenas com `docker compose down -v` os dados são apagados).
- Este projeto foi desenvolvido e testado em ambiente Ubuntu (via VirtualBox), mas por ser inteiramente conteinerizado com Docker, funciona da mesma forma em Windows, macOS ou Linux, desde que o Docker esteja instalado e em execução.
- Importante: se você alterar qualquer informação de conexão (nome do banco, usuário, senha, host ou porta), certifique-se de atualizar o valor em todos os lugares onde aparece, não só no .env. Caso os valores ficarem divergentes entre os arquivos, a conexão vai falhar mesmo que o .env esteja correto.

---

## Autor

Desenvolvido por Jonathan Ferreira Ribeiro como projeto de estudo em Engenharia de Dados / ETL.