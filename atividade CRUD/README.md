# API da Cidadela

API REST para cadastrar e consultar personagens e casas de Westeros. O projeto usa FastAPI, SQLModel, Pydantic e SQLite. Ao criar um personagem com o JSON simples da atividade, a API localiza a casa pelo nome (sem diferenciar maiúsculas de minúsculas) ou cria a casa automaticamente, mantendo o vínculo em `casa_id`.

## Requisitos

- Python 3.10 ou superior
- pip

## Instalação e execução

No terminal, na pasta do projeto:

```bash
python -m venv .venv
```

Se o comando `python` não estiver disponível no Windows e você tiver o `uv` instalado, use `uv venv .venv` para criar o mesmo ambiente.

Ative o ambiente virtual:

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate
```

Instale as dependências e inicie a API:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

No PowerShell, os comandos também podem ser executados diretamente pelo Python do ambiente virtual: `\.venv\Scripts\python.exe -m pip install -r requirements.txt` e `\.venv\Scripts\python.exe -m uvicorn app.main:app --reload`.

O banco SQLite `cidadela.db` é criado na pasta do projeto na primeira inicialização.

## Testes

```bash
pytest
```

Os testes criam um banco SQLite em memória usando `StaticPool`; os dados de teste não são gravados no banco do projeto.

## Exemplo de criação de personagem

`POST /personagens`:

```json
{
  "nome": "Arya Stark",
  "casa": "Stark",
  "titulo": "Ninguém",
  "idade": 18,
  "vivo": true
}
```

Os campos `nome` e `casa` são obrigatórios e não podem ser vazios. `idade` pode ser omitida ou nula, mas quando informada deve ser maior ou igual a zero. Campos obrigatórios ausentes e valores inválidos retornam `422 Unprocessable Entity`.

## Endpoints

| Método | Rota | Parâmetros / corpo | Sucesso | Outros status |
|---|---|---|---|---|
| `POST` | `/personagens` | JSON com `nome`, `casa`; `titulo`, `idade`, `vivo` opcionais | `201 Created` | `422` validação |
| `GET` | `/personagens` | Query opcional: `casa` (case-insensitive), `offset` (padrão 0), `limit` (padrão 10, máximo 100) | `200 OK` | `422` parâmetros inválidos |
| `GET` | `/personagens/{personagem_id}` | ID inteiro no caminho | `200 OK` | `404 Not Found`, `422` ID inválido |
| `PUT` | `/personagens/{personagem_id}` | ID no caminho e JSON completo do personagem | `200 OK` | `404 Not Found`, `422` validação |
| `DELETE` | `/personagens/{personagem_id}` | ID inteiro no caminho | `204 No Content` (sem corpo) | `404 Not Found`, `422` ID inválido |
| `POST` | `/casas` | JSON com `nome`; `lema` e `regiao` opcionais | `201 Created` | `409 Conflict` nome duplicado, `422` validação |
| `GET` | `/casas` | Query opcional: `offset` (padrão 0), `limit` (padrão 10, máximo 100) | `200 OK` | `422` parâmetros inválidos |
| `GET` | `/casas/{casa_id}` | ID inteiro no caminho; inclui personagens vinculados | `200 OK` | `404 Not Found`, `422` ID inválido |
| `GET` | `/` | — | `200 OK` | — |

## Demonstração (Swagger /docs)

Com a API em execução, abra [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) e experimente as rotas.

As capturas abaixo foram feitas na documentação interativa do Swagger com respostas reais da API:

### Personagens

![POST Personagens — criação com resposta 201](docs/print_post.jpg)

![GET Personagens — filtro por casa e paginação](docs/print_get.jpg)

### Casas

![POST Casas — criação com resposta 201](docs/print_post_casa.jpg)

![GET Casas — listagem paginada](docs/print_lista_casas.jpg)

![GET Casa por ID — casa e personagens vinculados](docs/print_casas.jpg)
