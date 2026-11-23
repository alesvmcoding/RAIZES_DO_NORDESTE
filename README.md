# API Raízes do Nordeste

API acadêmica para demonstrar pedidos multicanal, estoque por unidade e pagamento simulado.

## Requisitos

- Python 3.11 ou superior
- SQLite (incluído no Python)

## Instalação no Windows

No PowerShell, dentro da pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edite `.env` e defina um `JWT_SECRET_KEY` aleatório. Para gerar uma chave local:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

## Banco e execução

```powershell
alembic upgrade head
uvicorn app.main:app --reload
```

A documentação interativa fica em http://127.0.0.1:8000/docs e o OpenAPI em http://127.0.0.1:8000/openapi.json.

## Fluxo principal

1. Faça login em `POST /auth/token` usando formulário (`username` recebe o e-mail e `password` a senha).
2. Consulte `GET /units` e `GET /units/1/menu`.
3. Crie um pedido em `POST /orders`, informando `unit_id`, `canalPedido` e os itens.
4. Registre o pagamento simulado em `POST /orders/{id}/payment` com `result` igual a `APPROVED` ou `DECLINED`.
5. Após aprovação, a cozinha pode marcar `PRONTO`; o atendente pode marcar `ENTREGUE`.

O preço é calculado pela API. O estoque é reservado ao criar o pedido e restaurado em caso de pagamento recusado ou cancelamento permitido. A recusa encerra o pedido como `CANCELADO`. O endpoint `/audit` é restrito aos perfis `ADMIN` e `GERENTE`.

## Endpoints

| Método | Rota | Acesso |
|---|---|---|
| `POST` | `/auth/register` | Público; cria perfil `CLIENTE` |
| `POST` | `/auth/token` | Público |
| `GET` | `/auth/me` | Autenticado |
| `PATCH` | `/auth/me/loyalty-consent` | Autenticado |
| `GET` | `/units` | Público |
| `GET` | `/units/{unit_id}/menu` | Público |
| `POST` | `/orders` | Cliente ou equipe autorizada |
| `GET` | `/orders` | Autenticado; cliente vê somente os próprios pedidos |
| `GET` | `/orders/{order_id}` | Autenticado; cliente vê somente o próprio pedido |
| `POST` | `/orders/{order_id}/payment` | Dono do pedido ou equipe autorizada |
| `PATCH` | `/orders/{order_id}/status` | Conforme perfil e transição |
| `GET` | `/audit` | Gerente ou administrador |

Erros seguem o formato JSON do FastAPI, por exemplo `{"detail":"Estoque insuficiente para Tapioca de queijo"}`.

## Testes reproduzíveis

Importe `postman/raizes-backend.postman_collection.json` no Postman, inicie a API e execute as requisições na ordem da coleção. Ela cobre cenários positivos e negativos de autenticação, validação, estoque, pagamento e mudança de status. Os resultados esperados estão em [docs/plano-de-testes.md](docs/plano-de-testes.md).

## Escopo acadêmico

O MVP implementa autenticação, unidades, cardápio, estoque por unidade e o fluxo de pedidos com pagamento simulado. A preferência de fidelidade pode ser registrada e revogada; cálculo/resgate de pontos, campanhas e relatórios consolidados permanecem como evoluções. O pagamento, perfis e dados de demonstração são apenas para uso local.

Veja também [privacidade e segurança](docs/privacidade-seguranca.md), [diagramas](docs/diagramas.md) e [requisitos](docs/requisitos.md).

As credenciais seed exibidas pela aplicação são exclusivas do ambiente local de demonstração. Nunca reutilize essas senhas fora do projeto.
