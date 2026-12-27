# Grupo 14

Tema: Sistema de agendamentos de uma barbearia.

Integrantes do Grupo 14:

- **Maria Cecília Martins Sousa (Líder):** organização, revisão, merges, manutenção de `docker-compose.yml` e `.env.example`, e integração do projeto.
- **Ícaro Diniz Novais dos Santos:** modelagem (`Agendamento`, migration e admin), correção do serializer e roteamento, endpoint de resumo, documentação inicial com prints e merges dos pull requests #1 a #4.
- **Raimundo Nonato Vieira de Sousa:** validações iniciais no serializer, filtros na view, ação `marcar_falta` e configuração de `urls.py`.
- **Júlia Bianca Fontenelle Sousa:** auxílio inicial na elaboração do README.
- **Francilene Reis Pimenta:** auxílio inicial na elaboração do README.

Objetivo: Criar uma API para gerenciar os agendamentos de uma barbearia.

Ferramentas usadas: Python 3.12, Django, Django REST Framework, MySQL, Docker Compose, Git e GitHub.

Funcionalidades: Cadastro, consulta, edição e exclusão de agendamentos, filtros por serviço e data, validações de dados, ações para marcar falta, concluir e cancelar, paginação, resumo e painel administrativo.

## Como executar

```powershell
git clone https://github.com/ceci-maria/desafio_django.git
cd desafio_django
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

API: http://127.0.0.1:8000/api/agendamentos/

Admin: http://127.0.0.1:8000/admin/

## Endpoints

| Método | Rota | Função | Retorno |
|---|---|---|---|
| GET | /api/agendamentos/ | Listar | 200 |
| POST | /api/agendamentos/ | Cadastrar | 201 |
| GET | /api/agendamentos/1/ | Consultar | 200 |
| PUT | /api/agendamentos/1/ | Editar | 200 |
| PATCH | /api/agendamentos/1/ | Editar parcialmente | 200 |
| DELETE | /api/agendamentos/1/ | Excluir | 204 |
| POST | /api/agendamentos/1/marcar_falta/ | Marcar falta | 200 |
| POST | /api/agendamentos/1/concluir/ | Concluir agendamento | 200 |
| POST | /api/agendamentos/1/cancelar/ | Cancelar agendamento | 200 |
| GET | /api/agendamentos/resumo/ | Resumo | 200 |

O número 1 representa o ID do agendamento.

O campo `status` é somente leitura: enviá-lo em `POST`, `PUT` ou `PATCH` não altera o status. A mudança só é permitida pelas ações `POST /api/agendamentos/{id}/marcar_falta/`, `POST /api/agendamentos/{id}/concluir/` e `POST /api/agendamentos/{id}/cancelar/`. Todas exigem que o status atual seja `agendado`.

As respostas da listagem são paginadas em até **10 itens por página**. Use o parâmetro `?page=2` para consultar a página seguinte.

## Filtros

Serviço: /api/agendamentos/?servico=corte

Data: /api/agendamentos/?data=2027-01-10

As duas consultas retornam o formato paginado abaixo, com os campos do serializer:

Resposta de `GET /api/agendamentos/?servico=corte`:

```json
{
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
        {
            "id": 1,
            "cliente_nome": "Carlos",
            "telefone": "98900000001",
            "servico": "corte",
            "data_hora": "2027-01-10T14:00:00-03:00",
            "valor": "30.00",
            "status": "agendado"
        }
    ]
}
```

Resposta de `GET /api/agendamentos/?data=2027-01-10`:

```json
{
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
        {
            "id": 1,
            "cliente_nome": "Carlos",
            "telefone": "98900000001",
            "servico": "corte",
            "data_hora": "2027-01-10T14:00:00-03:00",
            "valor": "30.00",
            "status": "agendado"
        }
    ]
}
```

## Regras de validação

- `valor` deve ser maior que zero.
- `telefone` deve conter 10 ou 11 dígitos com DDD; aceita máscara, como `(98) 98900-0001`, e é armazenado apenas com os dígitos.
- `cliente_nome` deve ter pelo menos 2 caracteres e não pode ser composto apenas por números.
- `data_hora` deve estar no futuro ao criar um agendamento.

## Exemplo de POST

```json
{
    "cliente_nome": "Carlos",
    "telefone": "98900000001",
    "servico": "corte",
    "data_hora": "2027-01-10T14:00:00-03:00",
    "valor": "30.00"
}
```

Resposta do POST (201) e exemplo de GET por ID (200):

```json
{
    "id": 1,
    "cliente_nome": "Carlos",
    "telefone": "98900000001",
    "servico": "corte",
    "data_hora": "2027-01-10T14:00:00-03:00",
    "valor": "30.00",
    "status": "agendado"
}
```

No GET geral os agendamentos aparecem em uma lista paginada. O status devolvido é `agendado`; o campo não é controlado pelo corpo do POST.

## Exemplo de PUT

```json
{
    "cliente_nome": "Carlos",
    "telefone": "98900000001",
    "servico": "combo",
    "data_hora": "2027-01-10T14:00:00-03:00",
    "valor": "60.00",
    "status": "agendado"
}
```

## Exemplo de PATCH

```json
{
    "valor": "50.00"
}
```

O PUT e o PATCH retornam os dados atualizados do agendamento com código 200. O campo `status` pode aparecer na representação, mas é somente leitura e não é alterado por essas requisições.

## Ações de status

Use POST sem corpo JSON para executar uma destas ações:

- `/api/agendamentos/1/marcar_falta/` — altera `agendado` para `faltou`.
- `/api/agendamentos/1/concluir/` — altera `agendado` para `concluido`.
- `/api/agendamentos/1/cancelar/` — altera `agendado` para `cancelado`.

Todas retornam o agendamento atualizado com código 200 e só podem ser usadas quando o status atual é `agendado`.

## DELETE

DELETE /api/agendamentos/1/

Retorna 204 sem conteúdo.

## Resumo

GET /api/agendamentos/resumo/

```json
{
    "total": 1,
    "agendados": 1,
    "concluidos": 0,
    "faltou": 0,
    "cancelados": 0
}
```

## Erros

### 400 - Requisição inválida

Exemplo de `POST /api/agendamentos/1/marcar_falta/` quando o agendamento já está concluído ou cancelado:

```json
{
    "detail": "A ação só é permitida para agendamentos com status 'agendado'."
}
```

Exemplo de resposta para `GET /api/agendamentos/?data=2026-02-30` ou `GET /api/agendamentos/?data=abc`:

```json
{
    "detail": "Data inválida. Use o formato AAAA-MM-DD."
}
```

### 404 - Agendamento não encontrado

Resposta de `GET /api/agendamentos/999999/`:

```json
{
    "detail": "Not found."
}
```

### 405 - Método não permitido

Resposta de `POST /api/agendamentos/resumo/`:

```json
{
    "detail": "Method \"POST\" not allowed."
}
```

## Testes

Execute a suíte automatizada com:

```bash
python manage.py test
```

A suíte contém **17 testes** cobrindo CRUD, paginação, validações, filtros, bloqueio de alteração direta do status, ações de status, resumo e erros 400, 404 e 405.

Coleção Postman: [colecao/barbearia_api.postman_collection.json](./colecao/barbearia_api.postman_collection.json).

Prints dos testes: [evidencias](./evidencias).
