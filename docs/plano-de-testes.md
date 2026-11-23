# Plano de testes da API

Antes de iniciar a API, copie `.env.example` para `.env`, configure uma chave JWT aleatória com pelo menos 32 caracteres e defina senhas locais para `SEED_ADMIN_PASSWORD`, `SEED_CLIENT_PASSWORD`, `SEED_KITCHEN_PASSWORD` e `SEED_ATTENDANT_PASSWORD`. As contas seed são criadas somente quando a senha correspondente está preenchida. Na aba **Variables** da coleção Postman, use os mesmos valores em `seedAdminPassword`, `seedClientPassword`, `seedKitchenPassword` e `seedAttendantPassword`. Não publique `.env` nem reutilize senhas pessoais.

Execute a coleção `postman/raizes-backend.postman_collection.json` com a API ligada. As requisições de login guardam os tokens e os identificadores retornados. As chamadas de apoio incluem login de administrador, unidade inexistente e auditoria como CLIENTE e ADMIN.

| ID | Cenário | Resultado esperado |
|---|---|---|
| T01 | Login válido do cliente | `200`, token Bearer retornado |
| T02 | Consultar unidades | `200`, unidade de demonstração listada |
| T03 | Consultar cardápio da unidade | `200`, produtos com disponibilidade |
| T04 | Criar pedido com itens válidos e canal APP | `201`, total calculado e status `AGUARDANDO_PAGAMENTO` |
| T05 | Aprovar pagamento mock | `200`, pagamento `APROVADO` e pedido `EM_PREPARACAO` |
| T06 | Cliente tenta marcar pedido como pronto | `403` |
| T07 | Filtrar pedidos por canal | `200`, pedido criado aparece no filtro APP |
| T08 | Cozinha marca pedido como pronto | `200`, status `PRONTO` |
| T09 | Atendente marca pedido como entregue | `200`, status `ENTREGUE` |
| T10 | Consultar pedidos sem token | `401` |
| T11 | Criar pedido sem `canalPedido` | `422` |
| T12 | Criar pedido acima do estoque disponível | `409` |
| T13 | Recusar pagamento mock | `200`, pagamento `RECUSADO`, pedido cancelado e estoque restaurado |
| T14 | Revogar consentimento de fidelidade | `200`, preferência `false` e data da alteração registrada |

Execute T01–T09 em sequência para o fluxo aprovado. T13 tem duas chamadas próprias: criar segundo pedido e depois recusar seu pagamento. A coleção salva o ID desse pedido separado. T14 pode ser executado ao final. Para repetir os cenários, use uma base limpa removendo `raizes.db` e aplique novamente `alembic upgrade head`; a API recriará os dados seed ao iniciar.

As contas seed existentes não têm a senha redefinida automaticamente. Se a base já tiver sido inicializada antes de configurar as variáveis, preserve os dados necessários e recrie a base local para que os novos hashes sejam gerados.
