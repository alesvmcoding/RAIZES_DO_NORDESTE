# Privacidade e segurança

Este é um modelo acadêmico. As bases abaixo são hipóteses de projeto para o cenário descrito e devem ser validadas pelo controlador antes de qualquer uso real.

| Dados | Finalidade | Base legal considerada | Controle no MVP |
|---|---|---|---|
| Nome e e-mail | Criar conta, identificar o cliente e atender pedidos | Execução de contrato ou procedimentos preliminares, conforme art. 7º, V, da LGPD | Cadastro mínimo; resposta não inclui senha |
| Senha | Autenticar a conta | Necessária para a finalidade de autenticação | Armazenada somente como hash Argon2 |
| Itens, unidade, canal, valores e status do pedido | Processar e acompanhar a compra | Execução de contrato, conforme art. 7º, V | A API calcula valores e registra apenas o resultado do pagamento mock |
| Preferência de fidelidade | Participar de fidelidade e personalização opcional | Consentimento específico e revogável, conforme arts. 7º, I, e 8º | Opt-in no cadastro e alteração/revogação em `PATCH /auth/me/loyalty-consent`, com data registrada |
| Identificador do usuário e ações administrativas | Rastrear alterações de pedido e consentimento | Interesse legítimo em segurança e auditoria, sujeito a avaliação de necessidade e balanceamento pelo controlador | Logs limitados a ação, entidade e identificador; sem senha ou dados de pagamento |

O consentimento para fidelidade é opcional e não condiciona a criação de conta nem a realização de pedidos. Ao revogá-lo, o sistema deixa de considerar a preferência como autorizada para usos futuros de fidelidade; o protótipo não apaga pedidos que precisem ser mantidos para cumprir obrigações próprias da operação.

O princípio de necessidade orienta a coleta ao mínimo adequado para cada finalidade. O protótipo não coleta CPF, data de nascimento, dados de cartão ou dados pessoais sensíveis. O pagamento é simulado e nenhum dado financeiro real é enviado ou armazenado.

Uma implantação real ainda precisaria definir prazos de retenção e descarte, canal para atender direitos dos titulares, política de acesso, proteção de segredos, backups e avaliação formal da base legal dos logs. A chave JWT deve ser aleatória, mantida fora do código e diferente entre ambientes.

## Referências

- BRASIL. Lei nº 13.709, de 14 de agosto de 2018 (Lei Geral de Proteção de Dados Pessoais), especialmente arts. 6º, 7º, 8º e 18. <https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm>.
- AUTORIDADE NACIONAL DE PROTEÇÃO DE DADOS. Guia orientativo: princípios da finalidade, adequação e necessidade. <https://www.gov.br/anpd/pt-br/centrais-de-conteudo/materiais-educativos-e-publicacoes/guia_lgpd_final.pdf>.
