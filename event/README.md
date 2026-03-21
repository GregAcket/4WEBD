## Prerequisites
```bash
cd event
pip install -r requirements.txt
```

## Running

### From terminal
```bash
cd event
uvicorn main:app --port 8003 --reload
```

### From dockerfile
```bash
docker build -t event-service ./event
docker run --rm -p 8003:8003 --name event-service event-service
```

### With docker-compose
```bash
docker compose up event
```

### Swagger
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
