# Omnie Attendance

Attendance app monorepo with:

- `apps/api`: FastAPI + MSSQL backend
- `apps/web`: Next.js App Router + React + TypeScript + MUI frontend
- Docker Compose for local SQL Server

## Requirements

- Node.js 18+
- npm 10+
- Python 3.11+
- Docker for MSSQL

## Scripts

- `npm run dev`
- `npm run build`
- `npm run lint`
- `npm run typecheck`

## Notes

- The web app expects environment values from `.env.example`.
- The API uses the same admin credentials for scaffolded login flow and MSSQL-ready settings.

## App Structure

- `src/app/(public)/`
- `src/app/administrator/`
- `src/app/administrator/secure/`
- `src/components/common/`
- `src/components/layout/`
- `src/components/public/`
- `src/components/admin/`
