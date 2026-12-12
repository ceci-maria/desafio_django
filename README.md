# Grupo 14 — Sistema de Agendamentos de Barbearia

API REST desenvolvida com Django e Django REST Framework para gerenciar clientes, barbeiros, serviços e agendamentos de uma barbearia.

## Tecnologias utilizadas

- Python 3.12
- Django 5.2
- Django REST Framework
- MySQL 8.0
- Docker e Docker Compose
- DBeaver
- Git e GitHub

## 1. Estrutura do banco de dados

O banco possui quatro entidades principais:

- **Cliente:** armazena os dados dos clientes.
- **Barbeiro:** armazena os dados dos profissionais.
- **Servico:** armazena os serviços oferecidos pela barbearia.
- **Agendamento:** registra os horários e relaciona cliente, barbeiro e serviço.

### Diagrama ER

```mermaid
erDiagram
    CLIENTE ||--o{ AGENDAMENTO : possui
    BARBEIRO ||--o{ AGENDAMENTO : atende
    SERVICO ||--o{ AGENDAMENTO : identifica

    CLIENTE {
        bigint id PK
        varchar nome
        varchar telefone UK
        varchar email
        text observacoes
    }

    BARBEIRO {
        bigint id PK
        varchar nome
        varchar telefone UK
        decimal comissao_percentual
        boolean ativo
    }

    SERVICO {
        bigint id PK
        varchar nome UK
        text descricao
        integer duracao_min
        decimal preco
    }

    AGENDAMENTO {
        bigint id PK
        bigint cliente_id FK
        bigint barbeiro_id FK
        bigint servico_id FK
        datetime data_hora
        decimal valor
        varchar status
    }
```

### Campos e relacionamentos

| Entidade | Campos |
|---|---|
| Cliente | nome, telefone, email, observacoes |
| Barbeiro | nome, telefone, comissao_percentual, ativo |
| Servico | nome, descricao, duracao_min, preco |
| Agendamento | cliente, barbeiro, servico, data_hora, valor, status |

Os relacionamentos são feitos através de `ForeignKey`, representando relações de um para muitos (1:N).

### Integridade dos relacionamentos

Os três relacionamentos utilizam `on_delete=PROTECT` e `related_name="agendamentos"`.

- Cliente: impede excluir um cliente que possui agendamentos.
- Barbeiro: impede excluir um barbeiro que possui agendamentos.
- Serviço: impede excluir um serviço utilizado em agendamentos.

Os telefones de clientes e barbeiros são únicos, assim como o nome do serviço.

## 2. Configuração do projeto

### Requisitos

- Python 3.12
- Docker Desktop
- Git

### Clonar o repositório

```powershell
git clone https://github.com/ceci-maria/desafio_django.git
cd desafio_django
```

### Configurar as variáveis de ambiente

Copie o arquivo de exemplo:

```powershell
Copy-Item .env.example .env
```

Abra o `.env` e substitua as senhas de exemplo.

As variáveis `MYSQL_PASSWORD` e `DB_PASSWORD` devem possuir o mesmo valor. O banco, usuário e demais configurações também devem corresponder.

O arquivo `.env` não deve ser enviado ao GitHub.

### Iniciar o MySQL com Docker

Com o Docker Desktop aberto, execute:

```powershell
docker compose up -d
```

Verifique o container:

```powershell
docker compose ps
```

O serviço `mysql-desafio` deve apresentar o status `healthy`.

### Criar ambiente virtual

```powershell
python -m venv venv
```

Ative o ambiente:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### Instalar dependências

```powershell
python -m pip install -r requirements.txt
```

### Executar migrations

```powershell
python manage.py migrate
```

Verifique se existem migrations pendentes:

```powershell
python manage.py makemigrations --check
```

### Criar superusuário

```powershell
python manage.py createsuperuser
```

### Iniciar o servidor

```powershell
python manage.py runserver
```

A API estará disponível em:

`http://127.0.0.1:8000/api/`

O painel administrativo estará disponível em:

`http://127.0.0.1:8000/admin/`

## 3. Conexão com DBeaver

Para conectar ao MySQL pelo DBeaver, utilize:

| Campo | Valor |
|---|---|
| Host | 127.0.0.1 |
| Porta | 3306 |
| Database | desafio_db |
| Usuário | desafio_user |
| Senha | DB_PASSWORD do .env |

Nas propriedades do driver MySQL, configure `allowPublicKeyRetrieval` como `TRUE`.

## 4. Endpoints da API

### Clientes

| Método | Endpoint | Função |
|---|---|---|
| GET | `/api/clientes/` | Listar clientes |
| POST | `/api/clientes/` | Cadastrar cliente |
| GET | `/api/clientes/<id>/` | Consultar cliente |
| PUT/PATCH | `/api/clientes/<id>/` | Editar cliente |
| DELETE | `/api/clientes/<id>/` | Excluir cliente |

Exemplo de cadastro:

```json
{
    "nome": "Carlos Silva",
    "telefone": "98912345678",
    "email": "carlos@email.com",
    "observacoes": "Cliente de teste"
}
```

### Barbeiros

| Método | Endpoint | Função |
|---|---|---|
| GET | `/api/barbeiros/` | Listar barbeiros |
| POST | `/api/barbeiros/` | Cadastrar barbeiro |
| GET | `/api/barbeiros/<id>/` | Consultar barbeiro |
| PUT/PATCH | `/api/barbeiros/<id>/` | Editar barbeiro |
| DELETE | `/api/barbeiros/<id>/` | Excluir barbeiro |

Exemplo de cadastro:

```json
{
    "nome": "João",
    "telefone": "98987654321",
    "comissao_percentual": "40.0",
    "ativo": true
}
```

### Serviços

| Método | Endpoint | Função |
|---|---|---|
| GET | `/api/servicos/` | Listar serviços |
| POST | `/api/servicos/` | Cadastrar serviço |
| GET | `/api/servicos/<id>/` | Consultar serviço |
| PUT/PATCH | `/api/servicos/<id>/` | Editar serviço |
| DELETE | `/api/servicos/<id>/` | Excluir serviço |

Exemplo de cadastro:

```json
{
    "nome": "Corte",
    "descricao": "Corte tradicional",
    "duracao_min": 30,
    "preco": "25.00"
}
```

### Agendamentos

| Método | Endpoint | Função |
|---|---|---|
| GET | `/api/agendamentos/` | Listar agendamentos |
| POST | `/api/agendamentos/` | Cadastrar agendamento |
| GET | `/api/agendamentos/<id>/` | Consultar agendamento |
| PUT/PATCH | `/api/agendamentos/<id>/` | Editar agendamento |
| DELETE | `/api/agendamentos/<id>/` | Excluir agendamento |
| POST | `/api/agendamentos/<id>/marcar_falta/` | Marcar falta |
| GET | `/api/agendamentos/resumo/` | Consultar resumo |

Exemplo de cadastro:

```json
{
    "cliente": 1,
    "barbeiro": 1,
    "servico": 1,
    "data_hora": "2027-01-15T10:00:00-03:00",
    "valor": "25.00",
    "status": "agendado"
}
```

Os campos `cliente`, `barbeiro` e `servico` recebem os IDs dos registros já cadastrados.

## 5. Filtros

É possível filtrar os agendamentos pelos relacionamentos e pela data.

| Filtro | Exemplo |
|---|---|
| Cliente | `/api/agendamentos/?cliente=1` |
| Barbeiro | `/api/agendamentos/?barbeiro=1` |
| Serviço | `/api/agendamentos/?servico=1` |
| Data | `/api/agendamentos/?data=2027-01-15` |

Os filtros podem ser combinados na mesma requisição.

## 6. Resumo dos agendamentos

Endpoint:

`GET /api/agendamentos/resumo/`

Retorna a quantidade total de agendamentos e a quantidade separada por status.

Exemplo:

```json
{
    "total": 10,
    "agendados": 5,
    "concluidos": 2,
    "faltou": 1,
    "cancelados": 2
}
```

## 7. Validações e códigos HTTP

| Código | Significado |
|---|---|
| 200 | Requisição realizada com sucesso |
| 201 | Registro criado |
| 204 | Registro excluído |
| 400 | Dados inválidos ou ID relacionado inexistente |
| 404 | Registro não encontrado |
| 405 | Método HTTP não permitido |
| 409 | Conflito de horário ou tentativa de excluir registro protegido |

A API impede a exclusão de clientes, barbeiros e serviços que estejam associados a agendamentos.

Também verifica conflitos de horário e impede novos agendamentos com barbeiros inativos.

## 8. Painel administrativo

O Django Admin permite gerenciar as quatro entidades.

Foram configuradas colunas, filtros e campos de pesquisa para facilitar a administração dos registros.

## 9. Evidências do DBeaver

Os prints da conexão MySQL, das tabelas e do diagrama ER devem ficar na pasta `evidencias/`.

Arquivos previstos:

- `evidencias/tabelas_mysql.png`
- `evidencias/diagrama_er.png`

## 10. Testes

Para executar os testes automatizados:

```powershell
python manage.py test
```

Também é possível verificar a configuração do projeto com:

```powershell
python manage.py check
python manage.py makemigrations --check
```

---

Projeto desenvolvido pelo Grupo 14 — Barbearia.