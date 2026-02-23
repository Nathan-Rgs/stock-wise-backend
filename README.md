# Backend Stock Management

Este projeto utiliza FastAPI e SQLite.

## Instalação

1.  Crie um ambiente virtual (opcional mas recomendado):
    ```bash
    python -m venv venv
    venv\Scripts\activate
    ```
2.  Instale as dependências:
    ```bash
    pip install -r requirements.txt
    ```

## Execução

1.  Para iniciar o servidor:

    ```bash
    python run.py
    ```

    O servidor rodará em `http://localhost:8000`.

2.  Para popular o banco de dados com dados iniciais:
    ```bash
    python populate.py
    ```

## Documentação API

Acesse `http://localhost:8000/docs` para ver a documentação interativa da API (Swagger UI).

Credentials for testing (seeded):

- User: admin@vidaracoes.com.br / Password: admin123 (Access to all tenants)
- User: estoque.oleo@vidaracoes.com.br / Password: user123 (Access to OLEO tenant)
