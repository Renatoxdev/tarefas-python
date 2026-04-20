# API Lista de Tarefas

## Descrição

API REST simples para gerenciamento de tarefas utilizando FastAPI,
SQLAlchemy e autenticação básica. A aplicação é containerizada com
Docker e orquestrada com Docker Compose.

## Pré-requisitos

-   Docker
-   Docker Compose

## Clonar o repositório

``` bash
git clone <URL_DO_REPOSITORIO>
cd <NOME_DO_REPOSITORIO>
```

## Configuração de variáveis de ambiente

O projeto já inclui um arquivo `.env` com valores padrão:

    MEU_USUARIO=admin
    MINHA_SENHA=admin123
    DATABASE_URL=sqlite:///./tarefas.db
    PYTHONUNBUFFERED=1

Se necessário, altere esses valores antes de subir os containers.

## Build e execução com Docker Compose

Para construir a imagem e iniciar os containers em segundo plano:

``` bash
docker-compose up --build -d
```

A API estará disponível em:

    http://localhost:8000

## Parar os containers

``` bash
docker-compose down
```

## Endpoints principais

### Adicionar tarefa

POST /adiciona

Body:

``` json
{
  "nome": "Tarefa 1",
  "descricao": "Descrição da tarefa",
  "concluida": false
}
```

### Listar tarefas

GET /exibir?page=1&size=10&sort_by=nome

### Marcar tarefa como concluída

PUT /atualiza?nome=Tarefa 1

### Deletar tarefa

DELETE /deletar?nome=Tarefa 1

## Autenticação

Todos os endpoints utilizam autenticação HTTP Basic.

Exemplo com curl:

``` bash
curl -u admin:admin123 http://localhost:8000/exibir
```

## Observações

-   O banco de dados SQLite é criado automaticamente na inicialização.
-   O volume Docker está configurado para refletir alterações locais no
    container.
