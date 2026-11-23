services/auth-service/
├── Dockerfile
├── requirements.txt
└── app/
    ├── __init__.py
    ├── main.py          # main FastAPI app
    ├── core/
    │   ├── __init__.py
    │   ├── config.py    # env and constant value
    │   └── security.py  # Verify OIDC Telegram, crate/decode JWT, HTTPBearer
    ├── schemas/
    │   ├── __init__.py
    │   └── auth.py      # Pydantic Models (Request, Response, Error)
    └── routers/
        ├── __init__.py
        └── auth.py      # Endpoint /telegram and /me