## Prérequis
- docker

## Installation

Construction des conteneurs :
```bash
docker compose up --build event
```

## Usage

Utiliser le docker-compose : 
```bash
docker compose up event
```

## Documentation
Une documentation swagger est displonible à l'url suivant : [http://localhost:8003/docs/](http://localhost:8003/docs/)


## Endpoints

| Méthode | Endpoint | Description | Permission |
|--------|------|-------------|--------------- |
| GET | `/health` | Health check | 
| GET | `/events` | List events (pagination + filter by status) |
| GET | `/events/{id}` | Get a single event |
| POST | `/events` | Create an event | Operator, Admin
| PATCH | `/events/{id}` | Update an event | Operator, Admin
| DELETE | `/events/{id}` | Soft-delete an event | Operator, Admin
