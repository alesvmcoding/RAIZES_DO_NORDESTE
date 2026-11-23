# Requisitos e escopo do MVP

## Requisitos funcionais

| ID | Requisito | Situação |
|---|---|---|
| RF01 | Cadastrar cliente e autenticar por e-mail e senha | Implementado |
| RF02 | Autorizar operações conforme perfil | Implementado: cliente, cozinha, atendente, gerente e administrador |
| RF03 | Consultar unidades ativas e cardápio por unidade | Implementado |
| RF04 | Criar pedido com unidade, itens e canal de origem obrigatório | Implementado; `canalPedido` aceita APP, TOTEM, BALCAO, PICKUP e WEB |
| RF05 | Calcular total no servidor e manter preço praticado em cada item | Implementado com valores decimais |
| RF06 | Validar e reservar estoque da unidade | Implementado; reserva no pedido e restauração em recusa/cancelamento |
| RF07 | Simular pagamento aprovado ou recusado e guardar retorno | Implementado; não há provedor nem pagamento real |
| RF08 | Atualizar pedido no fluxo pagamento → preparo → pronto → entregue | Implementado com transições por perfil |
| RF09 | Filtrar pedidos por canal e status | Implementado |
| RF10 | Registrar consentimento opcional para fidelidade e permitir revogação | Implementado; não calcula pontos |
| RF11 | Acumular/resgatar pontos e aplicar promoções | Planejado; fora do fluxo executável do MVP |
| RF12 | Registrar ações sensíveis para auditoria | Implementado para criação, pagamento, alteração de status e consentimento |
| RF13 | Consolidar vendas e indicadores por unidade/região para a matriz | Planejado |
| RF14 | Gerenciar cadastro de unidades, produtos e entradas/saídas de estoque | Planejado; o MVP usa seed e consulta de cardápio |

## Requisitos não funcionais

| ID | Requisito | Tratamento no MVP |
|---|---|---|
| RNF01 | Senhas protegidas | Hash Argon2; senha em texto puro não é persistida |
| RNF02 | Autenticação e autorização | JWT com expiração e regras simples por perfil |
| RNF03 | Minimização e finalidade no uso de dados | Cadastro limitado a nome, e-mail, hash de senha e escolha de fidelidade |
| RNF04 | Respostas e erros coerentes | HTTP status codes e resposta JSON padronizada pelo FastAPI |
| RNF05 | Rastreabilidade | Registros de auditoria com ator, ação, entidade e data |
| RNF06 | Persistência reproduzível | SQLite, SQLModel e migração Alembic versionada |
| RNF07 | Documentação da API | OpenAPI/Swagger gerado pelo FastAPI |
| RNF08 | Tolerância a falhas no pagamento | O gateway é simulado; aprovação e recusa têm fluxos separados; recusa cancela e restaura estoque |
| RNF09 | Desempenho e disponibilidade em pico | Requisito reconhecido; não medido nem demonstrado nesta versão local |
| RNF10 | Escalabilidade para várias unidades | Modelo associa estoque e pedido à unidade; implantação distribuída não faz parte do MVP |

## Priorização

O fluxo completo escolhido é **pedido → pagamento mock → atualização do status**. Cadastro, estoque por unidade, canal obrigatório, autorização e auditoria sustentam esse fluxo. A prioridade permite demonstrar uma operação persistida do início ao fim sem integrar um provedor de pagamento real.

Pontos, resgates, promoções, gestão administrativa completa, relatórios consolidados, métricas de disponibilidade e implantação em ambiente distribuído permanecem como evolução. O código e o documento de entrega devem manter essa distinção explícita.
