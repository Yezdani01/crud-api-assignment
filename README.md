# Task API

A small FastAPI service for managing a to-do list. The server starts with three example tasks. Changes are stored in memory and reset when the server restarts.

## Run locally

From the repository folder, create a virtual environment with Python 3.10 or newer and install the dependencies:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Start the server:

```sh
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

The API runs at [localhost:8000](http://localhost:8000/). Open [Swagger UI](http://localhost:8000/docs), expand an endpoint, and click **Try it out** to send a request.

## Endpoints

| Method | Path | Action | Success |
| --- | --- | --- | --- |
| GET | `/` | Show the API name, version, and task collection | 200 |
| GET | `/health` | Check that the server is running | 200 |
| GET | `/tasks` | List tasks | 200 |
| GET | `/tasks/{id}` | Read one task | 200 |
| POST | `/tasks` | Create a task from `{"title":"Buy milk"}` | 201 |
| PUT | `/tasks/{id}` | Update the title, the `done` flag, or both | 200 |
| DELETE | `/tasks/{id}` | Delete a task and return an empty body | 204 |
| GET | `/docs` | Open Swagger UI | 200 |
| GET | `/openapi.json` | Read the OpenAPI schema | 200 |
| GET | `/redoc` | Open the ReDoc API reference | 200 |

A new task starts with `done: false`. Titles must contain text, and `done` must be a JSON boolean. Invalid requests return `400` with an `error` message. A numeric task ID that does not exist returns `404`.

## Example response

```text
$ curl -i http://127.0.0.1:8000/tasks/1
HTTP/1.1 200 OK
date: Wed, 02 Dec 2026 14:58:48 GMT
server: uvicorn
content-length: 54
content-type: application/json

{"id":1,"title":"Read the API assignment","done":true}
```

## Swagger UI

![Swagger UI showing the Task API endpoints](swagger-ui.png)

## Authorship

Codex generated the implementation and verified the stage checkpoints. The Git history records those implementation stages.
