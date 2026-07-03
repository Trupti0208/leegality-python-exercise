# Network Route Optimization API

A production-grade REST API for optimizing network routes using Dijkstra's algorithm. Built with FastAPI, SQLAlchemy, and following clean architecture principles.

## Project Overview

This API provides endpoints for managing network nodes and edges, calculating shortest paths between nodes using Dijkstra's algorithm, and maintaining a history of route calculations. It is designed to be deployed in production environments with proper error handling, validation, logging, and database management.

## Architecture

The project follows clean architecture principles with clear separation of concerns:

- **API Layer**: FastAPI routers handle HTTP requests and responses
- **Service Layer**: Business logic and orchestration
- **Repository Layer**: Data access and database operations
- **Model Layer**: SQLAlchemy ORM models
- **Schema Layer**: Pydantic models for request/response validation
- **Algorithm Layer**: Dijkstra's algorithm implementation
- **Core Layer**: Configuration, database setup, exceptions, and logging

### Design Patterns

- **Repository Pattern**: Abstracts data access logic
- **Dependency Injection**: Uses FastAPI's dependency system
- **Service Layer Pattern**: Separates business logic from API layer
- **Factory Pattern**: Database session management

## Folder Structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py                      # Application entry point
│   ├── api/                         # API-related configurations
│   ├── core/                        # Core configurations
│   │   ├── config.py               # Application settings
│   │   ├── database.py             # Database session management
│   │   └── logging.py              # Logging configuration
│   ├── models/                      # SQLAlchemy ORM models
│   │   ├── node.py                 # Node model
│   │   ├── edge.py                 # Edge model
│   │   └── route_history.py        # Route history model
│   ├── schemas/                     # Pydantic schemas
│   │   ├── node.py                 # Node request/response schemas
│   │   ├── edge.py                 # Edge request/response schemas
│   │   └── route.py                # Route request/response schemas
│   ├── repositories/                # Data access layer
│   │   ├── base.py                 # Base repository
│   │   ├── node_repository.py      # Node data access
│   │   ├── edge_repository.py      # Edge data access
│   │   └── route_history_repository.py  # Route history data access
│   ├── services/                    # Business logic layer
│   │   ├── node_service.py         # Node business logic
│   │   ├── edge_service.py         # Edge business logic
│   │   └── route_service.py        # Route business logic
│   ├── algorithms/                  # Algorithm implementations
│   │   └── dijkstra.py             # Dijkstra's algorithm
│   ├── routers/                     # API route handlers
│   │   ├── nodes.py                # Node endpoints
│   │   ├── edges.py                # Edge endpoints
│   │   └── routes.py               # Route endpoints
│   ├── dependencies/                # FastAPI dependencies
│   │   └── database.py             # Database dependency
│   ├── middlewares/                 # Custom middlewares
│   │   └── logging.py              # Logging middleware
│   └── exceptions/                  # Custom exceptions
│       ├── exceptions.py           # Exception definitions
│       └── handler.py              # Exception handlers
├── tests/                           # Test suite
│   ├── __init__.py
│   ├── conftest.py                 # Pytest configuration
│   ├── test_algorithms.py          # Algorithm tests
│   ├── test_repositories.py        # Repository tests
│   ├── test_services.py            # Service tests
│   ├── test_api.py                 # API endpoint tests
│   └── test_integration.py         # Integration tests
├── alembic/                         # Database migrations
│   ├── versions/
│   │   └── 001_initial_migration.py
│   ├── env.py
│   └── script.py.mako
├── alembic.ini                      # Alembic configuration
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment variables template
├── .gitignore                       # Git ignore rules
├── Dockerfile                       # Docker configuration
├── docker-compose.yml               # Docker Compose (PostgreSQL)
├── docker-compose.dev.yml          # Docker Compose (SQLite)
├── pytest.ini                       # Pytest configuration
└── README.md                        # This file
```

## Setup

### Prerequisites

- Python 3.12 or higher
- pip (Python package manager)
- Docker and Docker Compose (optional, for containerized deployment)

### Virtual Environment

Create and activate a virtual environment:

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Unberry
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create environment file:
```bash
copy .env.example .env
```

4. Configure environment variables in `.env`:
```env
DATABASE_URL=sqlite:///./network_routes.db
LOG_LEVEL=INFO
```

For PostgreSQL:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/network_routes
```

### Database Setup

The application automatically creates tables on startup. For production use with migrations:

```bash
alembic upgrade head
```

To create new migrations:
```bash
alembic revision --autogenerate -m "description"
```

## Run Application

### Local Development

Run the application using uvicorn:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### Docker

**Using SQLite (Development):**
```bash
docker-compose -f docker-compose.dev.yml up
```

**Using PostgreSQL (Production):**
```bash
docker-compose up
```

The API will be available at `http://localhost:8000`

## Run Alembic

### Initialize Alembic (if not already initialized)

```bash
alembic init alembic
```

### Create Migration

```bash
alembic revision --autogenerate -m "migration description"
```

### Apply Migrations

```bash
alembic upgrade head
```

### Rollback Migrations

```bash
alembic downgrade -1
```

## Run Tests

Run all tests:

```bash
pytest
```

Run specific test file:

```bash
pytest tests/test_api.py
```

Run with coverage:

```bash
pytest --cov=app --cov-report=html
```

Run with verbose output:

```bash
pytest -v
```

## API Examples

### Swagger Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Sample Curl Commands

#### Create Node

```bash
curl -X POST "http://localhost:8000/nodes/" \
  -H "Content-Type: application/json" \
  -d '{"name":"ServerA"}'
```

**Response:**
```json
{
  "id": 1,
  "name": "ServerA"
}
```

#### Get All Nodes

```bash
curl -X GET "http://localhost:8000/nodes/"
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "ServerA"
  },
  {
    "id": 2,
    "name": "ServerB"
  }
]
```

#### Delete Node

```bash
curl -X DELETE "http://localhost:8000/nodes/1"
```

#### Create Edge

```bash
curl -X POST "http://localhost:8000/edges/" \
  -H "Content-Type: application/json" \
  -d '{"source":"ServerA","destination":"ServerB","latency":12.5}'
```

**Response:**
```json
{
  "id": 1,
  "source": "ServerA",
  "destination": "ServerB",
  "latency": 12.5
}
```

#### Get All Edges

```bash
curl -X GET "http://localhost:8000/edges/"
```

#### Delete Edge

```bash
curl -X DELETE "http://localhost:8000/edges/1"
```

#### Find Shortest Route

```bash
curl -X POST "http://localhost:8000/routes/shortest" \
  -H "Content-Type: application/json" \
  -d '{"source":"ServerA","destination":"ServerD"}'
```

**Response:**
```json
{
  "total_latency": 23.4,
  "path": ["ServerA", "ServerB", "ServerD"]
}
```

#### Get Route History

```bash
curl -X GET "http://localhost:8000/routes/history"
```

**Response:**
```json
[
  {
    "id": 1,
    "source": "ServerA",
    "destination": "ServerD",
    "total_latency": 23.4,
    "path": ["ServerA", "ServerB", "ServerD"],
    "created_at": "2024-01-01T00:00:00"
  }
]
```

#### Filter Route History

```bash
curl -X GET "http://localhost:8000/routes/history?source=ServerA&limit=10"
```

## API Endpoints

### Nodes

- `POST /nodes/` - Create a new node
- `GET /nodes/` - Get all nodes (with pagination)
- `DELETE /nodes/{id}` - Delete a node by ID

### Edges

- `POST /edges/` - Create a new edge
- `GET /edges/` - Get all edges (with pagination)
- `DELETE /edges/{id}` - Delete an edge by ID

### Routes

- `POST /routes/shortest` - Find shortest path between two nodes
- `GET /routes/history` - Get route calculation history (with filters)

### System

- `GET /` - API information
- `GET /health` - Health check endpoint

## Design Decisions

### Database Design

- **Normalized Schema**: Separate tables for nodes, edges, and route history
- **Foreign Keys**: Proper relationships with cascade delete for data integrity
- **Unique Constraints**: Prevent duplicate nodes and edges
- **Indexes**: Optimized for common query patterns
- **JSON Storage**: Path data stored as JSON for flexibility

### Algorithm Choice

- **Dijkstra's Algorithm**: Chosen for its efficiency in finding shortest paths in weighted graphs
- **Manual Implementation**: No external dependencies like NetworkX for better control and understanding
- **Time Complexity**: O((V + E) log V) using priority queue (heapq)

### Architecture Decisions

- **Clean Architecture**: Separation of concerns for maintainability
- **Repository Pattern**: Abstracts data access for easier testing and potential database changes
- **Service Layer**: Encapsulates business logic independent of API layer
- **Dependency Injection**: Facilitates testing and loose coupling

### Error Handling

- **Custom Exceptions**: Specific exceptions for different error scenarios
- **Global Exception Handler**: Centralized error handling for consistent responses
- **HTTP Status Codes**: Proper status codes for different scenarios (404, 409, 422, 500)

### Testing Strategy

- **Unit Tests**: Test individual components in isolation
- **Integration Tests**: Test component interactions
- **API Tests**: Test HTTP endpoints end-to-end
- **Algorithm Tests**: Verify algorithm correctness
- **High Coverage**: Target >95% code coverage

## Future Improvements

### Performance

- Implement caching for frequently accessed routes
- Add database connection pooling
- Implement query result caching
- Add pagination for all list endpoints

### Features

- Support for bidirectional edges
- Edge weights based on multiple factors (bandwidth, reliability)
- Route optimization with multiple constraints
- Real-time route updates
- WebSocket support for live updates
- Authentication and authorization
- Rate limiting
- API versioning

### Monitoring

- Add Prometheus metrics
- Implement distributed tracing
- Add performance monitoring
- Set up alerting for critical errors

### DevOps

- CI/CD pipeline configuration
- Automated testing in pipeline
- Database backup strategies
- Blue-green deployment
- Horizontal scaling support

### Documentation

- API versioning documentation
- Architecture decision records (ADRs)
- Contributing guidelines
- Code of conduct

## Tech Stack

- **Python 3.12**: Programming language
- **FastAPI**: Web framework
- **SQLAlchemy 2.x**: ORM
- **Pydantic v2**: Data validation
- **Alembic**: Database migrations
- **SQLite/PostgreSQL**: Database
- **Pytest**: Testing framework
- **httpx**: HTTP client for testing
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration

## License

This project is created as part of a technical exercise.

## Contact

For questions or issues, please contact the development team.
