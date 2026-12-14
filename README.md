# cotalab-api

API do CotaLab, responsável por registrar cotistas, aplicações e resgates e calcular o PL e a cota de um fundo de investimentos fictício. Ela recebe os pedidos da tela, aplica as regras do fundo e guarda os dados no banco. Construída com Python, FastAPI, SQLAlchemy e PostgreSQL.

## Como rodar

Pré-requisitos: Python 3.15 e Docker Desktop.

1. Crie o arquivo `.env` a partir do exemplo e troque a senha:

   ```powershell
   Copy-Item .env.example .env
   ```

2. Suba o banco PostgreSQL:

   ```powershell
   docker compose up -d
   ```

3. Crie o ambiente virtual, ative-o e instale as dependências (só na primeira vez):

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

4. Rode a API com um único comando:

   ```powershell
   uvicorn app.main:app --reload
   alembic upgrade head
   ```

5. Teste em http://127.0.0.1:8000/health. A documentação interativa está em http://127.0.0.1:8000/docs.

## Estrutura de pastas

```
app/
├── main.py          cria a aplicação e encaixa os routers
├── config.py        lê as configurações do .env
├── database.py      cria a conexão com o PostgreSQL
├── routers/         recebe o pedido HTTP e devolve a resposta com o status; não tem regra de negócio
├── services/        aplica as regras e decide o resultado; não conhece HTTP nem SQL
├── repositories/    único lugar que conversa com o banco; só consulta e grava, sem decidir nada
└── schemas/         define os campos da resposta (molde Pydantic) e alimenta a documentação em /docs
```

Caminho de uma requisição: `router → service → repository → banco`, e a resposta volta pelo mesmo caminho.

## Health check

`GET /health` informa se a API está de pé e se consegue falar com o banco.

| Situação | Status HTTP | JSON |
|---|---|---|
| Banco ligado | 200 | `{"status": "disponivel", "banco": "funcionando"}` |
| Banco desligado | 503 | `{"status": "indisponivel", "banco": "fora do ar"}` |

Se o banco não responder em 3 segundos, ele é considerado fora do ar. O erro completo vai só para o log do servidor, nunca para a resposta.

## Importar preços de fechamento

```powershell
python -m app.jobs.importar_precos --data 2026-12-11
```

- Importa os ativos do tipo `acao` pela [brapi](https://brapi.dev).
- Rodar de novo na mesma data atualiza o preço, sem duplicar.
- A falha em um ativo é registrada no log e os outros continuam. O comando termina com código 1.
- Dia sem pregão não grava nada.
- `BRAPI_TOKEN` (no `.env`) é necessário para tickers além de PETR4, VALE3, MGLU3 e ITUB4.
- O plano gratuito da brapi cobre os últimos 3 meses.

## Importar o CDI diário

```powershell
python -m app.jobs.importar_cdi --data 2026-12-11
```

- Busca a série 12 do SGS, a API pública do Banco Central (sem token).
- A taxa é gravada em % ao dia.
- Rodar de novo na mesma data atualiza a taxa, sem duplicar.
- Dia sem CDI (fim de semana ou feriado) gera um aviso e não grava nada.
- Se a API falhar, o erro é registrado no log e o comando termina com código 1.