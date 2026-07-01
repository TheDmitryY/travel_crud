# Travel Company Planning API

A backend management application built with **FastAPI** that helps travelers plan trips, collect places to visit (using real-time validation against the **Art Institute of Chicago API**), and attach notes.

The project is structured according to **Clean Architecture** principles and implements the **Repository Pattern** to decouple the business logic from data access details.

---

## 🚀 Tech Stack
* **Framework:** FastAPI (Python 3.13+)
* **Database & ORM:** PostgreSQL (v16) with SQLAlchemy (v2.x) and `asyncpg` (Async driver)
* **Caching:** Redis (v8.4) with `redis-py` (Async client)
* **Security & Auth:** JSON Web Tokens (JWT) via `PyJWT` and password hashing with `Argon2ID` (`passlib`)
* **HTTP Client:** `httpx` (for third-party API communication)
* **Dependency Manager:** `uv` (Astral's fast packaging manager)
* **DevOps/Proxy:** Nginx reverse-proxy & Docker Compose (Swarm-ready)

---

## 🏗️ Architecture Design
The codebase is structured under the `app` directory:
```text
app/
├── api/                  # Entry points / Controllers (FastAPI Routers)
├── core/                 # Core configs, settings, and request middlewares
├── domain/               # Core Business Logic
│   ├── models/           # Pydantic input/output schemas
│   ├── repositories/     # Domain repository interfaces (Contracts)
│   └── services/         # Use Case Services (Business rules & validators)
└── infrastructure/       # Data source adapters & implementation
    ├── database/         # SQLAlchemy schemas and DB Session setup
    │   └── repositories/ # Database-specific Repository implementations (SQLAlchemy)
    └── dependecies/      # Dependency injectors (get_db, get_project_service, etc.)
```

---

## 🔒 Business & Validation Rules
1. **Third-Party Validation:** When adding a place, the system sends an HTTP GET request to `https://api.artic.edu/api/v1/artworks/{external_id}`. If the artwork doesn't exist (404), the request is rejected with `422 Unprocessable Content`.
2. **Artwork Caching:** The responses from the Art Institute API are stored in Redis under the `artwork:{id}` key with a **1-hour TTL** to optimize performance.
3. **Limit of 10 Places:** Projects cannot contain more than 10 places. 
4. **Duplicate Prevention:** A place with the same `external_id` cannot be added to the same project twice.
5. **Project Auto-Completion:** When all places inside a project are marked as visited (`is_visited = True`), the parent project automatically shifts to `is_completed = True`.
6. **Deletion Block:** A project **cannot** be deleted if any of its places are already marked as visited.

---

## 📦 How to Run Locally

### Prerequisites
* Docker and Docker Compose installed.
* Python 3.13+ and `uv` package manager (optional, if running backend outside Docker).

---

### Method A: Fully Dockerized Setup
This runs the API, Nginx proxy, Database, and Redis in a multi-container Docker network.

1. **Copy the Nginx configuration:**
   The original Nginx config file is owned by root inside the repository template. Copy the updated proxy configuration over it:
   ```bash
   sudo cp default.conf.new nginx/default.conf
   ```
2. **Start the containers:**
   ```bash
   docker compose up --build
   ```
3. **Access the API:**
   * Swagger Documentation: [http://127.0.0.1/docs](http://127.0.0.1/docs) (served via Nginx on port 80).
   * API endpoints root: `http://127.0.0.1/api/v1/`

---


### Method B: Docker Swarm Deployment
The `docker-compose.yaml` file includes swarm-friendly overlay network and replicas settings.

To deploy as a Swarm stack:
1. Initialize Swarm (if not done yet):
   ```bash
   docker swarm init
   ```
2. Deploy the stack:
   ```bash
   docker stack deploy -c docker-compose.yaml travel_app
   ```

---

## 🧪 Testing with Postman
A pre-configured Postman Collection is included in the project root:
* **File:** `travel_endpoints_postman.json`

### Import & Test:
1. Open Postman $\rightarrow$ **Import** $\rightarrow$ drag & drop the json file.
2. Under Variables, `baseUrl` is set to `http://127.0.0.1:8080` (or `http://127.0.0.1` if running via Docker/Nginx on port 80).
3. Execute **Register User** first, then **Login User**. 
4. **Login User** contains a test script that automatically extracts the generated token and sets the `{{token}}` variable. All subsequent authorized requests will use this token automatically.
