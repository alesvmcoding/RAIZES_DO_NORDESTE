# API Raízes do Nordeste

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![SQLModel](https://img.shields.io/badge/SQLModel-009485?style=for-the-badge&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Alembic](https://img.shields.io/badge/Alembic-Migrations-4B32C3?style=for-the-badge)
![JWT](https://img.shields.io/badge/JWT-Argon2-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white)
![Postman](https://img.shields.io/badge/Postman-FF6C37?style=for-the-badge&logo=postman&logoColor=white)

API acadêmica para demonstrar pedidos multicanal, estoque por unidade, pagamentos simulados e permissões por perfil.

## Requisitos

- Python 3.11 ou superior
- SQLite (incluído no Python)

## Estrutura do repositório

```text
RAIZES_DO_NORDESTE/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── security.py
├── docs/
│   ├── diagramas.md
│   ├── plano-de-testes.md
│   ├── privacidade-seguranca.md
│   └── requisitos.md
├── migrations/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       └── 0001_initial.py
├── postman/
│   └── raizes-backend.postman_collection.json
├── .env.example
├── alembic.ini
└── requirements.txt
```

## Instalação e configuração

Clone o repositório e crie o ambiente virtual na pasta do projeto:

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

**Linux / macOS (Bash):**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Abra `.env` e preencha `JWT_SECRET_KEY` com uma chave aleatória de pelo menos 32 caracteres. Gere uma com:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Defina também senhas próprias, com pelo menos 12 caracteres, para as quatro variáveis `SEED_*_PASSWORD`. Elas são usadas somente para criar as contas locais de demonstração. Não reutilize senhas pessoais.

| Variável | Conta criada | Perfil |
|---|---|---|
| `SEED_ADMIN_PASSWORD` | `admin@raizes.local` | ADMIN |
| `SEED_CLIENT_PASSWORD` | `cliente@raizes.local` | CLIENTE |
| `SEED_KITCHEN_PASSWORD` | `cozinha@raizes.local` | COZINHA |
| `SEED_ATTENDANT_PASSWORD` | `atendente@raizes.local` | ATENDENTE |

Sem uma senha configurada, a respectiva conta seed não é criada. O restante da API continua disponível e usuários registrados por `/auth/register` recebem perfil `CLIENTE`.

## Banco e execução

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

A documentação interativa fica em <http://127.0.0.1:8000/docs> e o OpenAPI em <http://127.0.0.1:8000/openapi.json>.

## Executar os cenários pelo Postman

Importe `postman/raizes-backend.postman_collection.json`. Na aba **Variables** da coleção, preencha `seedAdminPassword`, `seedClientPassword`, `seedKitchenPassword` e `seedAttendantPassword` com os mesmos valores definidos no `.env`. Execute as requisições na ordem da coleção; as chamadas de apoio salvam os tokens usados nos testes de pedido, status e auditoria.

A coleção cobre login, catálogo, criação de pedido, aprovação e recusa de pagamento, permissões dos perfis, filtros, falta de autenticação, validação de `canalPedido`, estoque insuficiente, unidade inexistente, auditoria e revogação de consentimento. O plano de testes está em [`docs/plano-de-testes.md`](docs/plano-de-testes.md).

## Fluxo e regras principais

O preço é calculado pela API. O estoque é reservado ao criar o pedido e restaurado quando o pagamento é recusado ou ocorre cancelamento permitido. O pagamento é simulado e não movimenta dinheiro. O endpoint `/audit` é permitido aos perfis `ADMIN` e `GERENTE`.

| Método | Rota | Acesso |
|---|---|---|
| `POST` | `/auth/register` | Público; cria perfil `CLIENTE` |
| `POST` | `/auth/token` | Público |
| `GET` | `/auth/me` | Autenticado |
| `PATCH` | `/auth/me/loyalty-consent` | Autenticado |
| `GET` | `/units` e `/units/{unit_id}/menu` | Público |
| `POST` / `GET` | `/orders` | Autenticado; cliente consulta somente os próprios pedidos |
| `POST` | `/orders/{order_id}/payment` | Dono do pedido ou equipe autorizada |
| `PATCH` | `/orders/{order_id}/status` | Conforme perfil e transição |
| `GET` | `/audit` | Gerente ou administrador |

## Segurança e escopo

O `.env`, o banco local, tokens e `.venv` não devem ser enviados ao repositório. O `.env.example` contém somente nomes de variáveis vazios. As contas seed e os dados de demonstração são destinados apenas ao ambiente local; não use essas configurações em produção.

O MVP implementa autenticação, unidades, cardápio, estoque por unidade e o fluxo de pedidos com pagamento simulado. Consentimento de fidelidade pode ser registrado e revogado; cálculo/resgate de pontos, campanhas e relatórios consolidados permanecem como evoluções.

Consulte também [privacidade e segurança](docs/privacidade-seguranca.md), [diagramas](docs/diagramas.md) e [requisitos](docs/requisitos.md).
