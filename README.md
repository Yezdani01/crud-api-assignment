# Task API with SQLite

Week 3 of the Backend AI Engineering track adds persistence to the Week 2 FastAPI task API. It uses Python's built-in `sqlite3` module because SQLite keeps the data in one file and needs no separate database server.

## Run locally

Clone the Week 3 branch and install the Python dependencies:

```sh
git clone --branch week-3-sqlite https://github.com/Yezdani01/crud-api-assignment.git
cd crud-api-assignment
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Start the server:

```sh
python -m uvicorn main:app
```

The API is available at [localhost:8000](http://localhost:8000/), with [Swagger UI](http://localhost:8000/docs).

On first startup the app creates `tasks.db` beside `main.py`, creates the `tasks` table, and inserts three sample tasks. The schema version and seeds are saved in one transaction, so subsequent restarts preserve changes, including an intentionally empty task list. The database file is Git-ignored. Set `TASKS_DB_PATH` to use a different file.

## Endpoints

| Method | Path | Action | Success |
| --- | --- | --- | --- |
| GET | `/` | Show API information | 200 |
| GET | `/health` | Check server health | 200 |
| GET | `/tasks` | List tasks | 200 |
| GET | `/tasks/{id}` | Get one task | 200 |
| POST | `/tasks` | Create a task with a non-empty title | 201 |
| PUT | `/tasks/{id}` | Update the title, the completion flag, or both | 200 |
| DELETE | `/tasks/{id}` | Delete one task | 204 |

Invalid input returns HTTP 400 with an error message. An unknown task ID returns HTTP 404 with `{"error":"Task not found"}`. The completion flag is returned as a JSON boolean.

## Verify persistence

Create a task, stop and restart the server, and list the tasks again:

```sh
curl -i http://localhost:8000/tasks -H 'Content-Type: application/json' -d '{"title":"Review SQLite"}'
curl -i http://localhost:8000/tasks
```

The restart check created two tasks and confirmed both were still present afterward. A separate CRUD check verified that a completed task stayed completed across another restart and that deleting it returned an empty HTTP 204 response. Three clean startups produced exactly three seed rows.

## Inspect the database

Open `tasks.db` in [DB Browser for SQLite](https://sqlitebrowser.org/dl/) and select the `tasks` table. The following query returned the one completed seed task before the manual update:

```sql
SELECT * FROM tasks WHERE done = 1;
```

The [SQLite exercise](docs/sqlite-exercises.md) records the queries and the changes visible through the API.

![Five saved task rows in DB Browser for SQLite](docs/sqlite-tasks.png)
