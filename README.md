# Revenda de Veículos

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

API para uma revenda de veículos: cadastro, edição, venda e listagem.
Trabalho substitutivo do Tech Challenge, Fase 1, Pós Tech SOAT (FIAP).

## Como executar

Pré-requisito: Docker com Docker Compose.

```bash
git clone https://github.com/Tiago-Machado/revenda-veiculos.git
cd revenda-veiculos
docker compose up
```

- Swagger: http://localhost:8000/docs
- Situação da API: http://localhost:8000/health

As tabelas são criadas automaticamente. Para parar, use `docker compose down`.
Para também apagar os dados, use `docker compose down -v`.

## Endpoints

| Método | Caminho | O que faz |
|---|---|---|
| POST | `/veiculos` | Cadastra um veículo |
| PUT | `/veiculos/{id}` | Edita um veículo à venda |
| POST | `/veiculos/{id}/venda` | Registra a venda, com CPF e data |
| GET | `/veiculos/a-venda` | Lista os veículos à venda, por preço crescente |
| GET | `/veiculos/vendidos` | Lista os veículos vendidos, por preço crescente |
| GET | `/veiculos/{id}` | Consulta um veículo e seu histórico |

### Exemplo

```bash
curl -X POST http://localhost:8000/veiculos \
  -H "Content-Type: application/json" \
  -d '{"placa":"BRA2E19","marca":"Fiat","modelo":"Argo","ano":2022,"cor":"Prata","preco":65000}'
```

Para vender, use o `id` da resposta:

```bash
curl -X POST http://localhost:8000/veiculos/ID_DO_VEICULO/venda \
  -H "Content-Type: application/json" \
  -d '{"cpf_comprador":"529.982.247-25","data_venda":"2026-12-25"}'
```

### Respostas de erro

| Código | Quando ocorre |
|---|---|
| 404 | Veículo não encontrado |
| 409 | Placa já cadastrada ou veículo já vendido |
| 422 | CPF, placa, preço, ano ou data inválidos |

## Como testar

Requer Python 3.12.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```

Os testes acima não precisam de banco. Para incluir os de integração com o
PostgreSQL, que cobrem também as vendas simultâneas:

```bash
docker compose -f docker-compose.testes.yml up -d --wait
DATABASE_URL_TESTE=postgresql+psycopg://teste:teste@localhost:55432/teste .venv/bin/python -m pytest
docker compose -f docker-compose.testes.yml down
```

## Como foi implementado

Python 3.12, FastAPI, SQLAlchemy, PostgreSQL 16 e Docker, com Arquitetura Hexagonal.

```mermaid
flowchart LR
    H["Adaptador de entrada: API FastAPI"] -->|chama| PE["Portas de entrada"]
    U["Casos de uso"] -.->|implementam| PE
    U --> D["Domínio"]
    U -->|usam| PS["Porta de saída: RepositorioVeiculos"]
    R["Adaptador de saída: PostgreSQL"] -.->|implementa| PS
```

| Pasta | Responsabilidade |
|---|---|
| `src/dominio` | Regras de negócio, só com a biblioteca padrão do Python |
| `src/aplicacao/portas/entrada.py` | O que o mundo externo pode pedir à aplicação |
| `src/aplicacao/portas/saida.py` | O que a aplicação precisa do mundo externo |
| `src/aplicacao/casos_de_uso` | Cadastrar, editar, vender e consultar |
| `src/adaptadores/entrada/http` | API REST |
| `src/adaptadores/saida/postgres` | Persistência |
| `src/main.py` | Único lugar que conhece todas as peças e as conecta |

As dependências apontam sempre para o domínio. Nos testes, o PostgreSQL é
substituído por um repositório em memória sem alterar nenhuma regra.

### Decisões

- **PostgreSQL:** transações e trava de linha, que evitam vender o mesmo veículo duas vezes.
- **Placa:** incluída como identificador único, pois os demais dados podem se repetir.
- **Histórico:** tabela própria, com a data de cada cadastro, edição e venda, em UTC.
- **Preço de venda:** gravado no momento da venda.
- **CPF:** validado pelos dígitos verificadores e mascarado nas respostas (LGPD).
- **Autenticação:** não solicitada no enunciado e fora do escopo desta versão.
- **Senha no `docker-compose.yml`:** apenas para uso local. Em produção, viria de um cofre de segredos.

## Documentação DDD

- [Linguagem ubíqua](docs/01-linguagem-ubiqua.md)
- [Domain storytelling](docs/02-domain-storytelling.md)
- [Event storming](docs/03-event-storming.md)

## Uso de IA

O código e a documentação foram desenvolvidos com o apoio de IA (Claude, da Anthropic).
