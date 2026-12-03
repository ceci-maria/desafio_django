<p align="center">
  <img src="./docs/banner.jpg" alt="Barbearia API — Sistema de Agendamentos em Django REST Framework" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12+" />
  <img src="https://img.shields.io/badge/Django-6.1-092E20?style=for-the-badge&logo=django&logoColor=white" alt="Django 6.1" />
  <img src="https://img.shields.io/badge/DRF-3.18-A30000?style=for-the-badge&logo=django&logoColor=white" alt="Django REST Framework 3.18" />
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite" />
  <img src="https://img.shields.io/badge/Testes-27%20passing-10B981?style=for-the-badge&logo=pytest&logoColor=white" alt="27 Testes Automatizados" />
</p>

# Barbearia API — Grupo 14

API RESTful para gerenciamento completo de agendamentos de uma barbearia, construída com **Django** e **Django REST Framework**.

> **Integrantes:** Maria Cecília (Líder), Ícaro Diniz, Raimundo Nonato e Francilene Pimenta .

---

## Visão Geral

O sistema centraliza o fluxo de agendamentos de clientes em uma barbearia, oferecendo:

- **CRUD completo** de agendamentos (`corte`, `barba` e `combo`)
- **Validações de negócio em português**: normalização de telefone com/sem máscara (10 ou 11 dígitos com DDD), bloqueio de datas passadas (na criação e no reagendamento), valor estritamente positivo e validação de nome
- **Filtros, busca e ordenação**: `?servico=`, `?data=`, `?status=`, `?search=` e `?ordering=`
- **Ação de domínio dedicada**: `POST /api/agendamentos/{id}/marcar_falta/` com guarda de estado
- **Resumo operacional otimizado**: `GET /api/agendamentos/resumo/` em uma única consulta SQL agregada
- **Painel administrativo customizado** com formatação de telefone e moeda, filtros laterais, hierarquia de datas e busca
- **Suíte de 27 testes automatizados** e **coleção Postman/Insomnia** pronta para importação

---

## Arquitetura da API

```mermaid
flowchart LR
    Client["Cliente HTTP\n(Postman / Frontend / cURL)"]
    Urls["config/urls.py\n(/api/ e /admin/)"]
    Router["agendamentos/urls.py\n(DefaultRouter + /resumo/)"]
    ViewSet["AgendamentoViewSet\n(CRUD + Filtros + marcar_falta)"]
    Resumo["resumo()\n(Agregação SQL única)"]
    Serializer["AgendamentoSerializer\n(Validações e Normalização)"]
    Model["Model Agendamento"]
    DB[("SQLite\ndb.sqlite3")]

    Client --> Urls
    Urls --> Router
    Router --> ViewSet
    Router --> Resumo
    ViewSet --> Serializer
    Serializer --> Model
    Resumo --> Model
    Model --> DB
```

### Ciclo de Vida do Agendamento

```mermaid
stateDiagram-v2
    [*] --> agendado: POST /api/agendamentos/
    agendado --> concluido: PUT / PATCH (atendimento realizado)
    agendado --> faltou: POST /marcar_falta/
    agendado --> cancelado: PUT / PATCH (cancelamento)
    concluido --> [*]
    faltou --> [*]
    cancelado --> [*]
```

### Fluxo da Ação `marcar_falta`

```mermaid
sequenceDiagram
    actor C as Cliente
    participant V as AgendamentoViewSet
    participant DB as SQLite

    C->>V: POST /api/agendamentos/{id}/marcar_falta/
    V->>DB: Busca agendamento por ID
    alt ID não existe
        V-->>C: 404 Not Found
    else status != "agendado"
        V-->>C: 400 Bad Request { erro, status_atual }
    else status == "agendado"
        V->>DB: UPDATE status = "faltou"
        V-->>C: 200 OK (JSON atualizado)
    end
```

---

## Estrutura do Projeto

```text
desafio_django/
├── agendamentos/
│   ├── migrations/
│   │   └── 0001_initial.py
│   ├── admin.py           # Painel administrativo customizado
│   ├── models.py          # Model Agendamento (serviços, status, ordenação)
│   ├── serializers.py     # Validações e normalização de campos
│   ├── tests.py           # 27 testes automatizados (CRUD, filtros, ações, validações)
│   ├── urls.py            # Rotas da API (/resumo/ + DefaultRouter)
│   └── views.py           # AgendamentoViewSet e endpoint resumo()
├── colecao/
│   └── barbearia_api.postman_collection.json
├── config/
│   ├── settings.py        # Configuração Django, DRF, pt-br e America/Sao_Paulo
│   └── urls.py            # Roteamento principal
├── docs/
│   └── banner.jpg
├── evidencias/            # Prints dos testes manuais
├── manage.py
├── requirements.txt
└── README.md
```

---

## Como Instalar e Executar

### 1. Clonar o repositório e criar o ambiente virtual

**Windows (PowerShell):**
```powershell
git clone https://github.com/ceci-maria/desafio_django.git
cd desafio_django
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
git clone https://github.com/ceci-maria/desafio_django.git
cd desafio_django
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Instalar dependências e preparar o banco

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- **API navegável (DRF):** `http://127.0.0.1:8000/api/agendamentos/`
- **Resumo:** `http://127.0.0.1:8000/api/agendamentos/resumo/`
- **Painel Admin:** `http://127.0.0.1:8000/admin/`

---

## Endpoints da API

| Método | Rota | Descrição | Status de Sucesso |
|---|---|---|---|
| `GET` | `/api/agendamentos/` | Lista agendamentos (com suporte a filtros, busca e ordenação) | `200 OK` |
| `POST` | `/api/agendamentos/` | Cadastra um novo agendamento | `201 Created` |
| `GET` | `/api/agendamentos/{id}/` | Consulta detalhes de um agendamento específico | `200 OK` |
| `PUT` | `/api/agendamentos/{id}/` | Atualiza todos os campos do agendamento | `200 OK` |
| `PATCH` | `/api/agendamentos/{id}/` | Atualiza parcialmente um ou mais campos | `200 OK` |
| `DELETE` | `/api/agendamentos/{id}/` | Remove um agendamento | `204 No Content` |
| `POST` | `/api/agendamentos/{id}/marcar_falta/` | Altera o status de `agendado` para `faltou` | `200 OK` |
| `GET` | `/api/agendamentos/resumo/` | Retorna contadores consolidados por status | `200 OK` |

### Filtros, Busca e Ordenação

| Parâmetro | Exemplo | Descrição |
|---|---|---|
| `servico` | `/api/agendamentos/?servico=corte` | Filtra por serviço (`corte`, `barba`, `combo`) |
| `status` | `/api/agendamentos/?status=agendado` | Filtra por status (`agendado`, `concluido`, `faltou`, `cancelado`) |
| `data` | `/api/agendamentos/?data=2027-01-10` | Filtra pela data (`AAAA-MM-DD`); formato inválido retorna `400` |
| `search` | `/api/agendamentos/?search=Carlos` | Busca textual por nome do cliente ou telefone |
| `ordering` | `/api/agendamentos/?ordering=-valor` | Ordena por `data_hora`, `valor`, `status` ou `cliente_nome` (use `-` para decrescente) |

---

## Regras de Validação

| Campo | Regra | Comportamento |
|---|---|---|
| `cliente_nome` | Obrigatório, mínimo de 2 caracteres úteis | Remove espaços extras; rejeita nome vazio (`400`) |
| `telefone` | 10 ou 11 dígitos (com DDD) | Aceita máscara como `(98) 99000-0001` e salva apenas dígitos |
| `servico` | Choices: `corte`, `barba`, `combo` | Valores fora da lista retornam `400` |
| `data_hora` | Deve estar no futuro na criação ou ao reagendar | Datas no passado retornam `400` |
| `valor` | Decimal estritamente maior que `0.00` | Zero ou valores negativos retornam `400` |
| `marcar_falta` | Apenas para registros com `status = "agendado"` | Outros status retornam `400` com `status_atual` |

---

## Exemplos de Uso (JSON)

### `POST /api/agendamentos/` — Cadastrar (`201 Created`)

**Requisição:**
```json
{
  "cliente_nome": "Carlos Silva",
  "telefone": "(98) 99000-0001",
  "servico": "corte",
  "data_hora": "2027-01-10T14:00:00-03:00",
  "valor": "35.00"
}
```

**Resposta (`201 Created`):**
```json
{
  "id": 1,
  "cliente_nome": "Carlos Silva",
  "telefone": "98990000001",
  "servico": "corte",
  "data_hora": "2027-01-10T14:00:00-03:00",
  "valor": "35.00",
  "status": "agendado"
}
```

### `PUT /api/agendamentos/1/` — Edição completa (`200 OK`)

```json
{
  "cliente_nome": "Carlos Silva",
  "telefone": "98990000001",
  "servico": "combo",
  "data_hora": "2027-01-10T15:00:00-03:00",
  "valor": "60.00",
  "status": "agendado"
}
```

### `PATCH /api/agendamentos/1/` — Edição parcial (`200 OK`)

```json
{
  "valor": "50.00"
}
```

### `POST /api/agendamentos/1/marcar_falta/` — Sucesso (`200 OK`) e Erro (`400 Bad Request`)

Não requer corpo JSON.

**Sucesso (`200 OK`):**
```json
{
  "id": 1,
  "cliente_nome": "Carlos Silva",
  "telefone": "98990000001",
  "servico": "combo",
  "data_hora": "2027-01-10T15:00:00-03:00",
  "valor": "50.00",
  "status": "faltou"
}
```

**Tentativa inválida (`400 Bad Request`):**
```json
{
  "erro": "Só é possível marcar falta para agendamentos com status 'agendado'.",
  "status_atual": "faltou"
}
```

### `GET /api/agendamentos/resumo/` — Resumo (`200 OK`)

```json
{
  "total": 5,
  "agendados": 2,
  "concluidos": 1,
  "faltou": 1,
  "cancelados": 1
}
```

### Códigos de Erro

| Código | Significado | Exemplo |
|---|---|---|
| `400 Bad Request` | Dados inválidos ou transição de status não permitida | Telefone curto, data passada, valor negativo, data de filtro malformada |
| `404 Not Found` | Recurso não encontrado | `GET /api/agendamentos/99999/` |
| `405 Method Not Allowed` | Verbo HTTP não suportado na rota | `DELETE /api/agendamentos/` |

---

## Testes Automatizados e Coleção HTTP

### Executar a suíte de testes

```bash
python manage.py test -v 2
```

A suíte em [`agendamentos/tests.py`](./agendamentos/tests.py) valida **27 cenários**:
- Model (`__str__`, ordenação padrão) e formatação no Django Admin
- CRUD completo (`200`, `201`, `204`) e erros (`400`, `404`, `405`)
- Normalização de telefone com máscara e rejeição de telefone, data, valor, nome e serviço inválidos
- Filtros (`?servico=`, `?status=`, `?data=`, `?search=`, `?ordering=`) e erro `400` em data inválida
- Ação `marcar_falta` (sucesso e guarda de estado)
- Endpoint `/resumo/` garantindo execução em **1 única query SQL** (`assertNumQueries(1)`)

### Coleção Postman / Insomnia / Thunder Client

Importe o arquivo [`colecao/barbearia_api.postman_collection.json`](./colecao/barbearia_api.postman_collection.json) no Postman, Insomnia ou Thunder Client para testar todos os endpoints e cenários de erro imediatamente.

---

## Evidências dos Testes

<details>
<summary>Clique para visualizar os prints dos testes da API</summary>

| Operação | Evidência |
|---|---|
| Cadastro (`POST`) | ![Cadastro](./evidencias/cadastro.png) |
| Consulta (`GET`) | ![Consulta](./evidencias/consulta.png) |
| Edição (`PUT`/`PATCH`) | ![Edição](./evidencias/edicao.png) |
| Exclusão (`DELETE`) | ![Exclusão](./evidencias/delete.png) |
| Filtros | ![Filtro](./evidencias/filtro.png) |
| Marcar Falta | ![Marcar Falta](./evidencias/marcar_falta.png) |
| Resumo | ![Resumo](./evidencias/resumo.png) |
| Validação (`400`) | ![Validação](./evidencias/validacao.png) |

</details>
