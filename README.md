Grupo 14

 Tema: sistema de agendamentos  de uma barbearia 

 Integrantes: Maria Cecília(Lider), Ícaro Diniz e Raimundo Nonato

 Objetivo: O objetivo do projeto é criar uma API para gerenciar os agendamentos de uma barbearia. O sistema permite cadastrar, consultar, editar e excluir agendamentos, além de controlar os serviços e o status de cada agendamento.

 Ferramentas usadas: Python 3.12,Django,Django REST Framework,SQLite,Git e GitHub

 Funcionalidades: Cadastro, consulta, edição e exclusão de agendamentos, filtro por serviço e data, validação de telefone e data, marcação de falta, resumo dos agendamentos por status e painel administrativo do Django.

 ## Como executar o projeto

Clonar o repositório:
```bash
git clone https://github.com/ceci-maria/desafio_django.git
cd desafio_django
```

Criar e ativar o ambiente virtual:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Instalar as dependências:
```bash
pip install -r requirements.txt
```

Aplicar as migrations e iniciar o servidor:
```bash
python manage.py migrate
python manage.py runserver
```

Acessar a API: http://127.0.0.1:8000/api/agendamentos/

Painel administrativo: http://127.0.0.1:8000/admin/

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

## Filtros

- Por serviço: /api/agendamentos/?servico=corte
- Por data: /api/agendamentos/?data=2026-12-10

## Erros

- 400: Dados inválidos ou marcação de falta indevida.
- 404: Agendamento não encontrado.
- 405: Método não permitido.