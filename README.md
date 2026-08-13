# Helpdesk API

API REST de chamados de suporte desenvolvida em Python com Flask, Flask-SQLAlchemy e SQLite, seguindo arquitetura em camadas.

## Estrutura

```text
helpdesk/
├── controllers/
│   ├── usuario_controller.py
│   └── chamado_controller.py
├── services/
│   ├── usuario_service.py
│   └── chamado_service.py
├── repositories/
│   ├── usuario_repository.py
│   └── chamado_repository.py
├── models/
│   ├── usuario.py
│   └── chamado.py
├── database.py
├── app.py
├── requirements.txt
├── README.md
└── helpdesk.db
```

### Responsabilidades

- **Controllers:** recebem requisições HTTP, fazem validações básicas e retornam respostas.
- **Services:** concentram as regras de negócio e coordenam os repositórios.
- **Repositories:** realizam operações de persistência usando SQLAlchemy.
- **Models:** representam as entidades do banco.
- **database.py:** configura o SQLAlchemy e o banco SQLite.
- **app.py:** cria a aplicação e registra os controllers.

## Requisitos

- Python 3.10 ou superior
- pip

## Instalação

No terminal, dentro da pasta `helpdesk`:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Execução

```bash
python app.py
```

A API será disponibilizada em:

```text
http://127.0.0.1:5000
```

O arquivo `helpdesk.db` é criado/atualizado automaticamente na raiz do projeto.

## Endpoints

| Método | Endpoint | Função |
|---|---|---|
| GET | `/usuarios` | Lista usuários |
| POST | `/usuarios/` | Cadastra usuário |
| PUT | `/usuarios` | Atualiza usuário; envie `id` no JSON |
| DELETE | `/usuarios` | Exclui usuário; envie `id` no JSON ou query string |
| GET | `/usuarios/Chamados` | Lista chamados associados aos usuários |\n| GET | `/usuarios/<id>/chamados` | Lista chamados de um usuário específico |
| GET | `/chamados` | Lista chamados |
| POST | `/chamados/` | Cadastra chamado |
| PUT | `/chamados` | Atualiza chamado; envie `id` no JSON |
| DELETE | `/chamados` | Exclui chamado; envie `id` no JSON ou query string |
| PATCH | `/chamados/<id>/iniciar` | Altera Aberto → Em atendimento |
| PATCH | `/chamados/<id>/encerrar` | Altera Em atendimento → Encerrado |
| GET | `/chamados/abertos` | Lista chamados abertos |
| GET | `/chamados/prioridade/alta` | Lista chamados de prioridade Alta |
| GET | `/estatisticas` | Retorna estatísticas do sistema |

## Exemplos de JSON

### Criar usuário

`POST /usuarios/`

```json
{
  "nome": "Maria Silva",
  "email": "maria@empresa.com",
  "setor": "Financeiro"
}
```

### Criar chamado

`POST /chamados/`

```json
{
  "titulo": "Computador não liga",
  "descricao": "O computador do setor financeiro não liga após pressionar o botão.",
  "prioridade": "Alta",
  "tecnico": "Carlos",
  "usuario_id": 1
}
```

O status inicial é sempre `Aberto`.

## Regras implementadas

### Usuários

- Nome obrigatório.
- E-mail obrigatório.
- E-mail único.
- Usuário com chamados não pode ser excluído.

### Chamados

- Título obrigatório e com pelo menos 5 caracteres.
- Descrição obrigatória e com pelo menos 10 caracteres.
- Usuário deve existir.
- Prioridade: `Baixa`, `Média` ou `Alta`.
- Status inicial: `Aberto`.
- Um usuário pode ter no máximo cinco chamados que não estejam `Encerrado`.

### Transição de status

```text
Aberto
   ↓
Em atendimento
   ↓
Encerrado
```

Não são permitidas as transições:

- Aberto → Encerrado
- Encerrado → Aberto
- Encerrado → Em atendimento

A alteração de status pelo `PUT /chamados` também é bloqueada; devem ser utilizados os endpoints específicos de transição.

## Estatísticas

`GET /estatisticas` retorna:

```json
{
  "usuarios": 15,
  "chamados": 48,
  "abertos": 10,
  "em_atendimento": 8,
  "encerrados": 30
}
```

Os valores são calculados diretamente a partir do banco.

## Códigos HTTP

- `200 OK`: consultas, atualizações e transições realizadas com sucesso.
- `201 Created`: criação de usuário ou chamado.
- `204 No Content`: exclusão realizada.
- `400 Bad Request`: dados inválidos ou regra de validação.
- `404 Not Found`: recurso inexistente.
- `409 Conflict`: operação conflitante com uma regra de negócio.

## Teste rápido com curl

Criar usuário:

```bash
curl -X POST http://127.0.0.1:5000/usuarios/ ^
  -H "Content-Type: application/json" ^
  -d "{\"nome\":\"Maria Silva\",\"email\":\"maria@empresa.com\",\"setor\":\"Financeiro\"}"
```

Criar chamado:

```bash
curl -X POST http://127.0.0.1:5000/chamados/ ^
  -H "Content-Type: application/json" ^
  -d "{\"titulo\":\"Computador não liga\",\"descricao\":\"O computador não liga após pressionar o botão.\",\"prioridade\":\"Alta\",\"usuario_id\":1}"
```

Iniciar:

```bash
curl -X PATCH http://127.0.0.1:5000/chamados/1/iniciar
```

Encerrar:

```bash
curl -X PATCH http://127.0.0.1:5000/chamados/1/encerrar
```
