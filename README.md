# CTOS ONE

Central de operações digitais autorizadas — inspirada conceitualmente no ctOS (Watch Dogs).

**Princípio fundamental:** o sistema gerencia **apenas** dispositivos, contas e redes que pertençam ao proprietário ou para os quais exista autorização explícita. Nenhuma funcionalidade de acesso clandestino, espionagem ou execução oculta é implementada ou será implementada.

## Versão atual (0.2.0)

- Backend FastAPI + SQLModel
- Autenticação JWT + roles (admin / operator / viewer)
- Cadastro de dispositivos com confirmação obrigatória de autorização
- Logs de auditoria
- Dashboard com indicadores
- Interface responsiva (Safari iPhone)
- Pronto para PostgreSQL no Render
- Frontend estático servido pelo próprio FastAPI (um único serviço)

## Estrutura

```
ctos-one/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── db.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── auth.py
│   │   ├── routers/
│   │   └── static/          # frontend (HTML/CSS/JS)
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── render.yaml
└── README.md
```

## Desenvolvimento local

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# edite .env se quiser

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Acesse: http://localhost:8000

No primeiro start, se `CTOS_BOOTSTRAP_ADMIN_EMAIL` e `CTOS_BOOTSTRAP_ADMIN_PASSWORD` estiverem definidos e não existir nenhum usuário, o admin é criado automaticamente.

## Publicação no Render (simples)

1. Faça push deste repositório para o GitHub.
2. No [Render Dashboard](https://dashboard.render.com) → **New** → **Blueprint**.
3. Conecte o repositório e selecione o `render.yaml`.
4. Antes de criar, defina no dashboard as variáveis:
   - `CTOS_BOOTSTRAP_ADMIN_EMAIL`
   - `CTOS_BOOTSTRAP_ADMIN_PASSWORD` (senha forte)
5. Ajuste `CTOS_CORS_ORIGINS` para a URL real que o Render atribuir (ex: `https://ctos-one-xxxx.onrender.com`).
6. Após o deploy, acesse a URL fornecida pelo Render.

O plano Free do Render hiberna após inatividade. O primeiro acesso após hibernação pode demorar ~30–50 s.

## Segurança

- Senhas com bcrypt
- JWT com expiração
- Confirmação explícita de autorização no cadastro de dispositivos
- Auditoria de ações sensíveis
- CORS configurável
- Secrets via variáveis de ambiente
- Sem endpoints de execução remota, captura de mídia ou acesso a redes de terceiros

## Limitações da versão atual

- Sem MFA / OIDC ainda
- Sem migrações Alembic (usa `create_all` — adequado para MVP)
- Frontend em vanilla JS (leve e estável no Safari)

## Próximas etapas sugeridas

- Alembic + migrações
- OIDC / MFA
- App Flutter (conforme ARCHITECTURE.md original)
- Exportação de relatórios de auditoria
