# Voluntariado Comunitário

API do projeto da disciplina de Fundamentos de Banco de Dados (UFC - Campus Quixadá). A ideia é conectar voluntários a oportunidades de ações sociais na cidade, gerenciando cadastros, inscrições, vagas e histórico de participações.

## Tecnologias

- Python 3.12
- FastAPI
- SQLAlchemy
- PostgreSQL

## Estrutura do projeto

- `database.py` - configuração da conexão com o PostgreSQL usando variáveis de ambiente
- `models.py` - tabelas e relacionamentos do banco
- `schemas.py` - validação dos dados de entrada e saída da API
- `main.py` - rotas da API
- `.env.example` - modelo das variáveis de ambiente necessárias para rodar o projeto

## Como rodar localmente

1. Instale as dependências:

```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary pydantic[email] python-dotenv
