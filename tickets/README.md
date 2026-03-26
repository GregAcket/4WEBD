## Prérequis
- docker

## Installation

Construction des conteneurs :
```bash
docker compose up --build tickets
```

## Usage

Utiliser le docker-compose
```bash
docker compose up tickets
```

## Documentation
Une documentation swagger est displonible à l'url suivant : [http://localhost:8004/docs/](http://localhost:8004/docs/)


## Endpoints

| Méthode | Endpoint | Description | Permission |
|---------|----------|-------------|------------|
| GET | /tickets/venues | Lister les salles | Authentifié |
| GET | /tickets/venues/{id} | Obtenir une salle | Authentifié |
| POST | /tickets/venues | Créer une salle | Operator, Admin |
| PATCH | /tickets/venues/{id} | Modifier une salle | Operator, Admin |
| DELETE | /tickets/venues/{id} | Supprimer une salle | Operator, Admin |
| GET | /tickets/zones | Lister les zones | Authentifié |
| GET | /tickets/zones/{id} | Obtenir une zone | Authentifié |
| POST | /tickets/zones | Créer une zone | Operator, Admin |
| PATCH | /tickets/zones/{id} | Modifier une zone | Operator, Admin |
| DELETE | /tickets/zones/{id} | Supprimer une zone | Operator, Admin |
| GET | /tickets/seats | Lister les places | Authentifié |
| GET | /tickets/seats/{id} | Obtenir une place | Authentifié |
| POST | /tickets/seats | Créer une place | Operator, Admin |
| PATCH | /tickets/seats/{id} | Modifier une place | Operator, Admin |
| DELETE | /tickets/seats/{id} | Supprimer une place | Operator, Admin |
| GET | /tickets | Lister les tickets | Authentifié |
| GET | /tickets/{id} | Obtenir un ticket | Authentifié |
| POST | /tickets/buy | Acheter un ticket | User |
| POST | /tickets/{id}/cancel | Annuler un ticket | User (propriétaire) |
| POST | /tickets/{id}/use | Valider un ticket à l'entrée | Operator, Admin |
