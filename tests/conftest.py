import os

# O main.py exige DATABASE_URL. Os testes da API usam o repositório em memória,
# então este endereço nunca é acessado.
os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://sem-conexao/teste")
