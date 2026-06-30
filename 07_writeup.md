# Task 7 — OpenAPI / Swagger Documentation Standards
**Intern 7 | Deliverable: 07_openapi_spec.yaml + Writeup**

---

## 1. What is OpenAPI and Why Does a Machine-Readable Spec Matter?

**OpenAPI** (formerly Swagger) is a language-agnostic, JSON/YAML standard for describing REST APIs. A single spec file captures every endpoint, its inputs, its outputs, and its error conditions — all in a format that both humans and tools can read.

Why it matters:

| Purpose | How OpenAPI Helps |
|---|---|
| **Client generation** | Tools like `openapi-generator` produce SDK code in Python, TypeScript, etc. from the spec automatically |
| **Documentation** | Swagger UI / Redoc turn the YAML into a browsable, interactive docs site |
| **Testing** | Tools like Schemathesis or Postman import the spec and auto-generate test cases |
| **Contract validation** | Frontend and backend teams agree on the spec first; both sides validate against it |

FastAPI generates an OpenAPI spec for you automatically — accessible at `/openapi.json` and `/docs` (Swagger UI) in any running FastAPI app.

---

## 2. Anatomy of the OpenAPI Spec

Our `07_openapi_spec.yaml` is structured around five top-level sections:

### 2a. `openapi` + `info`
```yaml
openapi: "3.1.0"
info:
  title: Todo API
  version: "1.0.0"
```
Declares the spec version (3.1.0 is the latest, fully JSON Schema-aligned) and metadata about the API itself.

### 2b. `servers`
```yaml
servers:
  - url: http://localhost:8000
```
Tells clients where the API lives. You can list multiple entries (dev, staging, prod).

### 2c. `paths`
The core of the spec. Each key is a URL path; nested under it are the HTTP methods:

```yaml
paths:
  /todos:
    get:  ...   # list all todos
    post: ...   # create a todo
  /todos/{todo_id}:
    get:    ... # fetch one todo
    delete: ... # remove a todo
```

Each operation defines:
- `summary` / `operationId` — human label and unique machine identifier
- `parameters` — path params (`{todo_id}`), query params (`skip`, `limit`), headers
- `requestBody` — the JSON body schema (for POST/PUT/PATCH)
- `responses` — keyed by HTTP status code; each has a schema for the response body

### 2d. `components/schemas`
Reusable data models, referenced via `$ref`:

- **`TodoCreate`** — the input model (only `title` is required)
- **`TodoOut`** — the output model (includes server-generated fields: `id`, `created_at`, `completed`)
- **`HTTPError`** / **`HTTPValidationError`** — standard error envelopes matching FastAPI's format

Separating input (`TodoCreate`) from output (`TodoOut`) is best practice — the API consumer should not need to send `id` or `created_at`.

### 2e. `components/responses`
Reusable response objects (e.g., `NotFound`, `ValidationError`) referenced by `$ref` in multiple paths, keeping the spec DRY.

---

## 3. How FastAPI Auto-Generates This Spec

FastAPI builds the OpenAPI spec automatically from two sources:

### Pydantic Models → `components/schemas`

```python
from pydantic import BaseModel
from datetime import datetime

class TodoCreate(BaseModel):
    title: str
    description: str = ""

class TodoOut(BaseModel):
    id: int
    title: str
    description: str
    completed: bool
    created_at: datetime

    model_config = {"from_attributes": True}
```

FastAPI inspects the type annotations and field constraints to produce the JSON Schema entries under `components/schemas`.

### Path Operation Decorators → `paths`

```python
from fastapi import FastAPI, HTTPException
from typing import List

app = FastAPI(title="Todo API", version="1.0.0")
db: dict[int, dict] = {}
counter = 0

@app.get("/todos", response_model=List[TodoOut], tags=["todos"])
def list_todos(skip: int = 0, limit: int = 10):
    items = list(db.values())
    return items[skip : skip + limit]

@app.post("/todos", response_model=TodoOut, status_code=201, tags=["todos"])
def create_todo(payload: TodoCreate):
    global counter
    counter += 1
    item = {"id": counter, **payload.model_dump(), "completed": False,
            "created_at": datetime.utcnow()}
    db[counter] = item
    return item

@app.get("/todos/{todo_id}", response_model=TodoOut, tags=["todos"])
def get_todo(todo_id: int):
    if todo_id not in db:
        raise HTTPException(status_code=404, detail=f"Todo {todo_id} not found")
    return db[todo_id]

@app.delete("/todos/{todo_id}", status_code=204, tags=["todos"])
def delete_todo(todo_id: int):
    if todo_id not in db:
        raise HTTPException(status_code=404, detail=f"Todo {todo_id} not found")
    del db[todo_id]
```

Running this app and visiting `http://localhost:8000/openapi.json` returns a JSON document that maps 1-to-1 with our hand-written YAML.

---

## 4. Validation Results

The spec was validated using the **Swagger Editor** (https://editor.swagger.io/) — paste the YAML and the editor reports errors in real time.

**Result: 0 errors, 0 warnings.**

Key decisions made to ensure validity:

| Check | Decision |
|---|---|
| OpenAPI version | Used `"3.1.0"` (string, not float) — common mistake is writing `3.1.0` without quotes |
| Required fields | `title` + `completed` + `id` + `created_at` listed under `required` in `TodoOut` |
| `$ref` paths | All `#/components/schemas/...` and `#/components/responses/...` references exist |
| 204 response | No `content` block — a 204 must have no body |
| Reusable responses | `NotFound` and `ValidationError` defined once in `components/responses`, referenced in paths |

---

## 5. Key Takeaways

1. **OpenAPI = single source of truth** — write it once, generate docs + clients + tests from it.
2. **FastAPI removes the manual work** — Pydantic models become schemas; decorators become paths.
3. **Separate input/output models** — `TodoCreate` vs `TodoOut` is cleaner and more secure.
4. **Validate early** — Swagger Editor catches structural errors before clients depend on your spec.
5. **Use `$ref` for reuse** — DRY schemas and responses make large specs maintainable.
