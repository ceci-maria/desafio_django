# Grupo 14

Tema: Sistema de agendamentos de uma barbearia.

Integrantes: Maria Cecília (Líder), Ícaro Diniz e Raimundo Nonato.

Objetivo: Criar uma API para gerenciar os agendamentos de uma barbearia.

Ferramentas usadas: Python 3.12, Django, Django REST Framework, SQLite, Git e GitHub.

Funcionalidades: Cadastro, consulta, edição e exclusão de agendamentos, filtros por serviço e data, validação de telefone e data, marcação de falta, resumo e painel administrativo.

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
| GET | /api/agendamentos/resumo/ | Resumo | 200 |

O número 1 representa o ID do agendamento.

## Filtros

Serviço: /api/agendamentos/?servico=corte

Data: /api/agendamentos/?data=2027-01-10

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

No GET geral os agendamentos aparecem em uma lista.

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

O PUT e o PATCH retornam os dados atualizados do agendamento com código 200.

## Marcar falta

POST /api/agendamentos/1/marcar_falta/

Não precisa enviar JSON. Retorna o agendamento com status faltou.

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

400 - Dados inválidos ou tentativa de marcar falta indevidamente.

404 - Agendamento não encontrado.

405 - Método não permitido.

## Testes

Testamos a API pelo navegador e pelo terminal. Conseguimos cadastrar, editar, excluir, filtrar e marcar falta. Também testamos com telefone errado, data passada e ID inexistente.

Prints dos testes: [evidencias](./evidencias).