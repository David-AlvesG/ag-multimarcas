# AG Multimarcas

Aplicação Django para catálogo e cadastro de veículos.

## Requisitos

- Python 3.12
- pip

## Instalação

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

A aplicação ficará disponível em `http://127.0.0.1:8000/`.

## Dados de demonstração

Ao aplicar as migrações, o projeto cria seis veículos de demonstração e o usuário:

- Usuário: `demo`
- Senha: `demo123`

Essas credenciais destinam-se apenas à demonstração local.

## Capturas de tela

![Catálogo com veículos de demonstração](docs/screenshots/catalogo.png)

![Detalhes do veículo e registro de interesse](docs/screenshots/detalhes-contato.png)

## URL publicada

Nenhuma URL publicada está configurada neste repositório ou no ambiente disponível para esta sessão. A aplicação precisa ser implantada em um provedor (por exemplo, Render, Railway ou similar) e a URL pública deve ser adicionada aqui após o deploy.

## Configuração

Copie `.env.example` para `.env` e ajuste os valores:

- `DJANGO_DEBUG`: `true` para desenvolvimento; use `false` em produção.
- `DJANGO_SECRET_KEY`: chave secreta longa e aleatória. É obrigatória com `DJANGO_DEBUG=false`.
- `DJANGO_ALLOWED_HOSTS`: hosts separados por vírgula.
- `DJANGO_DATABASE_PATH`: caminho do banco SQLite.
- `OPENAI_API_KEY`: opcional. Sem ela, o sistema usa uma descrição local de fallback.

Exemplo de execução com variáveis no terminal:

```bash
DJANGO_DEBUG=true \
DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(50))')" \
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1 \
python manage.py runserver
```

Nunca registre `.env`, chaves reais ou credenciais no controle de versão.

## Produção

Em produção, defina `DJANGO_DEBUG=false`, uma `DJANGO_SECRET_KEY` forte, os hosts reais em `DJANGO_ALLOWED_HOSTS` e execute atrás de um servidor HTTPS adequado. Este projeto usa SQLite por padrão; configure e faça backup do banco de acordo com o ambiente.

## Testes

```bash
python manage.py test
```

Os testes também são executados automaticamente pelo GitHub Actions em pushes e pull requests.
