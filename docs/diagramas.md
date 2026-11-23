# Diagramas da solução

Os diagramas representam o MVP implementado. Fidelidade completa, campanhas e relatórios da matriz aparecem como evolução conceitual e não como funcionalidades executáveis nesta versão.

## Casos de uso

```mermaid
flowchart LR
  Cliente[Cliente / App / Web / Totem]
  Atendente[Atendente]
  Cozinha[Cozinha]
  Admin[Gerente / Administrador]
  Gateway[Pagamento externo simulado]
  Sistema((API Raízes do Nordeste))
  Cliente -->|consultar cardápio| Sistema
  Cliente -->|criar e acompanhar pedido| Sistema
  Cliente -->|solicitar pagamento| Sistema
  Cliente -->|gerenciar consentimento| Sistema
  Atendente -->|criar ou entregar pedido| Sistema
  Cozinha -->|marcar pedido pronto| Sistema
  Admin -->|auditar operações| Sistema
  Sistema -->|simular aprovação ou recusa| Gateway
```

## Modelo entidade-relacionamento

```mermaid
erDiagram
  USER ||--o{ ORDERS : creates
  USER ||--o{ AUDITLOG : performs
  UNIT ||--o{ INVENTORY : owns
  PRODUCT ||--o{ INVENTORY : stocked_as
  UNIT ||--o{ ORDERS : receives
  ORDERS ||--|{ ORDERITEM : contains
  PRODUCT ||--o{ ORDERITEM : sold_as
  ORDERS ||--o{ PAYMENT : has

  USER {
    int id PK
    string name
    string email UK
    string password_hash
    string role
    boolean loyalty_consent
    datetime loyalty_consent_at
  }
  UNIT {
    int id PK
    string name
    string city
    boolean active
  }
  PRODUCT {
    int id PK
    string name
    decimal price
    boolean active
  }
  INVENTORY {
    int id PK
    int unit_id FK
    int product_id FK
    int quantity
  }
  ORDERS {
    int id PK
    int user_id FK
    int unit_id FK
    string channel
    string status
    decimal total
    datetime created_at
  }
  ORDERITEM {
    int id PK
    int order_id FK
    int product_id FK
    int quantity
    decimal unit_price
  }
  PAYMENT {
    int id PK
    int order_id FK
    string status
    string method
    string response_payload
    datetime created_at
  }
  AUDITLOG {
    int id PK
    int user_id FK
    string action
    string entity
    int entity_id
    datetime created_at
  }
```

## Organização em camadas

## Classes do domínio

```mermaid
classDiagram
  class User {
    +int id
    +string name
    +string email
    +string role
    +bool loyalty_consent
  }
  class Unit {
    +int id
    +string name
    +string city
  }
  class Product {
    +int id
    +string name
    +decimal price
  }
  class Inventory {
    +int unit_id
    +int product_id
    +int quantity
  }
  class Order {
    +int id
    +string channel
    +string status
    +decimal total
  }
  class OrderItem {
    +int order_id
    +int product_id
    +int quantity
    +decimal unit_price
  }
  class Payment {
    +int order_id
    +string status
    +string method
  }
  class AuditLog {
    +int user_id
    +string action
    +string entity
  }
  User "1" --> "0..*" Order : creates
  Unit "1" --> "0..*" Order : receives
  Unit "1" --> "0..*" Inventory : owns
  Product "1" --> "0..*" Inventory : stocked at
  Order "1" --> "1..*" OrderItem : contains
  Product "1" --> "0..*" OrderItem : referenced by
  Order "1" --> "0..*" Payment : paid through
  User "1" --> "0..*" AuditLog : triggers
```

## Organização em camadas

```mermaid
flowchart TB
  API[API FastAPI: rotas e contratos]
  Application[Aplicação: autenticação e fluxo de pedido]
  Domain[Domínio: pedido, estoque, pagamento e regras]
  Infrastructure[Infraestrutura: SQLModel, SQLite e gateway mock]
  Database[(SQLite)]
  Mock[Pagamento simulado]
  API --> Application
  Application --> Domain
  Application --> Infrastructure
  Infrastructure --> Database
  Infrastructure --> Mock
```

## Fluxo crítico

```mermaid
sequenceDiagram
  actor Cliente
  participant API
  participant DB as Banco de dados
  participant Mock as Pagamento mock
  Cliente->>API: Criar pedido com canalPedido e itens
  API->>DB: Validar estoque e reservar itens
  DB-->>API: Pedido aguardando pagamento
  API-->>Cliente: ID, total e status
  Cliente->>API: Solicitar pagamento
  API->>Mock: Simular aprovação ou recusa
  Mock-->>API: Resultado da simulação
  alt Pagamento aprovado
    API->>DB: Registrar pagamento e iniciar preparo
  else Pagamento recusado
    API->>DB: Cancelar pedido e restaurar estoque
  end
  API-->>Cliente: Status atualizado
```
