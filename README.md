# Collaborative To-Do List REST API

A small, persistent REST API built with Express 5 and Node.js's built-in SQLite driver. The database is created automatically at the configured path; no separate database server is required.

## Requirements

- Node.js 22.13 or newer (Node.js 26 is used for the supplied implementation)
- npm

## Setup

1. Copy `.env.example` to `.env`.
2. Run `npm install`.
3. Run `npm start` (or `npm run dev` while developing).
4. Open `http://localhost:3000` to use the visual task dashboard. The API listens at the same address; check `GET /health` for readiness.
5. Open `requests/api.http` in a compatible editor such as VS Code with the REST Client extension, or import `postman_collection.json` into Postman.

`DATABASE_PATH` defaults to `./data/tasks.sqlite`. The `data` directory and SQLite database are created automatically and persist between restarts. Set an absolute path in `.env` to store the database elsewhere. Do not commit `.env` or the database file. This project uses SQLite for a simple local setup; a shared production deployment should use a managed database and add authentication, authorization, migrations, backups, and rate limiting.

## Endpoints

| Method | Path | Result |
| --- | --- | --- |
| POST | `/api/tasks` | Create task, 201 |
| GET | `/api/tasks` | List tasks, 200 |
| GET | `/api/tasks?completed=true` | Filter by completion, 200 |
| GET | `/api/tasks/:id` | Fetch one task, 200 or 404 |
| PUT | `/api/tasks/:id` | Replace task fields, 200 or 404 |
| PATCH | `/api/tasks/:id` | Update supplied fields, 200 or 404 |
| DELETE | `/api/tasks/:id` | Delete task, 204 or 404 |

The task title is trimmed and required (1–100 characters). `isCompleted` defaults to `false`; dates are ISO-8601 strings or `null`. Invalid input receives a 400 JSON response; unexpected failures receive a generic 500 response without a stack trace.

## Environment variables

| Name | Default | Purpose |
| --- | --- | --- |
| `PORT` | `3000` | HTTP listening port |
| `DATABASE_PATH` | `./data/tasks.sqlite` | Persistent SQLite file path |
| `NODE_ENV` | `development` | Runtime environment label |

## Data model

`tasks`: `id` (UUID primary key), `title` (required, trimmed, maximum 100 characters), `description` (nullable text), `isCompleted` (boolean stored as 0/1, defaults false), `dueDate` (nullable ISO timestamp), `createdAt`, and `updatedAt` (ISO timestamps). A completion index supports the optional status filter.

## Demonstration notes

Use the ordered requests in `requests/api.http`: create, list, filter, fetch the returned ID, update, delete, then verify the deleted ID returns 404. Also demonstrate an empty title (400) and malformed JSON (400). The walkthrough script is in `WALKTHROUGH.md`.
