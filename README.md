# reservafacil
Aplicação de reserva/liberação para materiais e salas de instituições de ensino.

## Stack
- Back-end: FastAPI + SQLAlchemy + Alembic
- Front-end: React + TypeScript + Tailwind CSS (Vite)
- Banco: PostgreSQL
- Orquestração: Docker Compose

## Como rodar
1. Copie `.env.example` para `.env` (já incluído para ambiente local).
2. Execute:
   ```bash
   docker compose up --build
   ```
3. Acesse:
   - Front-end: http://localhost:5173
   - API: http://localhost:8000
   - Docs FastAPI: http://localhost:8000/docs
