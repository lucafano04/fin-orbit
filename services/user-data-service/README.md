services/user-data-service/
├── Dockerfile
├── requirements.txt
└── app/
    ├── __init__.py
    ├── main.py          # main FastAPI app
    ├── core/
    │   ├── __init__.py
    │   └── database.py  # Engine, SessionLocal, Base, get_db
    ├── models/
    │   ├── __init__.py
    │   └── user.py      # ORM SQLAlchemy Models (User, UserIdentity)
    ├── schemas/
    │   ├── __init__.py
    │   └── user.py      # Pydantic Schemas (Request / Response)
    └── routers/
        ├── __init__.py
        └── users.py     # Endpoint /users/