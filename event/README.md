## Prérequis
- docker

## Usage

Utiliser le docker-compose
```bash
docker compose up event
```

## Documentation
A swagger documentation page is available at : [http://localhost:8003/docs/](http://localhost:8003/docs/)


## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/events` | List events (pagination + filter by status) |
| GET | `/events/{id}` | Get a single event |
| POST | `/events` | Create an event |
| PATCH | `/events/{id}` | Update an event |
| DELETE | `/events/{id}` | Soft-delete an event |
