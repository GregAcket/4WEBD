<a id="readme-top"></a>

<br />
<div align="center">
    <div>
        <a href="https://moodle.supinfo.com/">
            <img src="logo-supinfo.jpg" alt="Logo" width="80" height="80">
        </a>
    </div>

<h3 align="center">4WEBD - Booking</h3>
</div>

<!-- TABLE OF CONTENTS -->
<details>
    <summary>Sommaire</summary>
    <ol>
        <li>
            <a href="#a-propos-du-projet">À propos du projet</a>
        </li>
        <li>
            <a href="#pour-commencer">Pour commencer</a>
            <ul>
                <li><a href="#prérequis">Prérequis</a></li>
                <li><a href="#installation">Installation</a></li>
            </ul>
        </li>
        <li><a href="#usage">Usage</a></li>
    </ol>
</details>

<!-- ABOUT THE PROJECT -->

## A propos du projet

<!-- ajouter description -->

L'application Booking est une application en microservices de gestion d'une billetterie de concerts et d'événements, pensée aussi bien pour les petites structures (écoles, événements locaux) que pour les tournées internationales.

Le système expose un ensemble d'APIs RESTful couvrant le cycle de vie complet de la billetterie :

- **Événements** : Gestion CRUD complète des événements
- **Utilisateurs** : Gestion CRUD complète des comptes et profils utilisateurs
- **Authentification & Autorisation** : Connexion sécurisée, authentification par token (JWT) et contrôle d'accès basé sur les rôles
- **Achat de billets** : Parcours d'achat complet
- **Notification** : Service complet de notifications par e-mail

<br/>
Les APIs ont été développées à l'aide des technologies suivantes :

[![C#][CSharp-badge]][CSharp-url]
[![.NET][DotNet-badge]][DotNet-url]
[![Python][Python-badge]][Python-url]
[![FastAPI][FastAPI-badge]][FastAPI-url]
[![Docker][Docker-badge]][Docker-url]
[![Nginx][Nginx-badge]][Nginx-url]
[![RabbitMQ][RabbitMQ-badge]][RabbitMQ-url]
[![SQL Server][SQLServer-badge]][SQLServer-url]
[![SQLite][SQLite-badge]][SQLite-url]
[![Stripe][Stripe-badge]][Stripe-url]
[![JWT][JWT-badge]][JWT-url]

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- GETTING STARTED -->

## Pour commencer

Le projet est constitué de plusieurs micro-services répertoriés dans des dossiers éponymes. Un fichier `docker-compose.yml` est présent à la racine du projet pour faciliter le lancement de l'application.

### Prérequis

Les seuls prérequis pour lancer le projet sont :

- **Docker**
- **Docker Compose**
- **.env**

### Installation

1. Cloner le repository

   ```sh
   git clone https://github.com/littleDiatom/4WEBD.git
   ```

2. Créer un fichier `.env` à la racine du projet en vous basant sur `.env.example`

3. Lancer le projet
   ```sh
   docker compose up --build
   ```

<br/>

> L'application sera disponible sur :
>
> AUTH_SERVICE_URL = http://auth-service:8080/ <br/>
> USER_SERVICE_URL = http://user-service:8080/ <br/>
> EVENT_SERVICE_URL = http://event:8080/ <br/>
> TICKETS_SERVICE_URL = http://tickets:8080/ <br/>
> RABBITMQ = http://localhost:15672/

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Usage

Lancer le projet en utilisant le docker compose :

```sh
   docker compose up
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Contributeurs

- [@GregAcket](https://github.com/GregAcket) - Développement C#
- [@littleDiatom](https://github.com/littleDiatom) - Développement Python

<!-- MARKDOWN LINKS & IMAGES -->

[CSharp-badge]: https://img.shields.io/badge/C%23-239120?style=for-the-badge&logo=csharp&logoColor=white
[CSharp-url]: https://learn.microsoft.com/dotnet/csharp/
[DotNet-badge]: https://img.shields.io/badge/.NET_9-512BD4?style=for-the-badge&logo=dotnet&logoColor=white
[DotNet-url]: https://dotnet.microsoft.com/
[Python-badge]: https://img.shields.io/badge/Python_3-3776AB?style=for-the-badge&logo=python&logoColor=white
[Python-url]: https://www.python.org/
[FastAPI-badge]: https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white
[FastAPI-url]: https://fastapi.tiangolo.com/
[Docker-badge]: https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white
[Docker-url]: https://www.docker.com/
[Nginx-badge]: https://img.shields.io/badge/Nginx-009639?style=for-the-badge&logo=nginx&logoColor=white
[Nginx-url]: https://nginx.org/
[RabbitMQ-badge]: https://img.shields.io/badge/RabbitMQ-FF6600?style=for-the-badge&logo=rabbitmq&logoColor=white
[RabbitMQ-url]: https://www.rabbitmq.com/
[SQLServer-badge]: https://img.shields.io/badge/SQL_Server-CC2927?style=for-the-badge&logo=microsoftsqlserver&logoColor=white
[SQLServer-url]: https://www.microsoft.com/sql-server
[SQLite-badge]: https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white
[SQLite-url]: https://www.sqlite.org/
[Stripe-badge]: https://img.shields.io/badge/Stripe-635BFF?style=for-the-badge&logo=stripe&logoColor=white
[Stripe-url]: https://stripe.com/
[JWT-badge]: https://img.shields.io/badge/JWT-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white

[JWT-url]: https://jwt.io/

'''mermaid
graph TD
CLIENT["🌐 Client\nPostman / Browser"]

        subgraph INFRA["Infrastructure"]
            NGINX["⚖️ Nginx\nLoad Balancer :8080"]
            GW1["🔀 API Gateway replica 1\nJWT validation\nX-User-Id / X-User-Role\nX-Stripe-Customer-Id"]
            GW2["🔀 API Gateway replica 2\nJWT validation\nX-User-Id / X-User-Role\nX-Stripe-Customer-Id"]
        end

        subgraph DOTNET["Services .NET (C#)"]
            AUTH["🔐 AuthService\n/api/auth/*\nregister · login\nrefresh · logout"]
            USER["👤 UserService\n/api/users/*\nCRUD · roles\nStripe UID"]
            NOTIF["📧 NotificationService\nemail confirmation\nemail rejet"]
        end

        subgraph PYTHON["Services Python (FastAPI)"]
            EVENT["📅 EventService\n/events/*\nCRUD événements\npublish · cancel"]
            TICKETS["🎟️ TicketsService\n/tickets/*\nbuy · cancel · use"]
            WORKER["⚙️ Payment Worker\nthread interne\npayment · refund\nevent.cancelled"]
        end

        subgraph DATABASES["Bases de données"]
            AUTHDB[("🗄️ AuthDB\nSQL Server\nusers · sessions")]
            USERDB[("🗄️ UserDB\nSQL Server\nusers · roles\nStripe IDs")]
            NOTIFDB[("🗄️ NotifDB\nSQL Server\nhistorique emails")]
            EVENTDB[("🗄️ EventDB\nSQLite\névénements")]
            TICKETSDB[("🗄️ TicketsDB\nSQLite\ntickets · paiements")]
        end

        subgraph MESSAGING["Messagerie"]
            RABBIT["🐇 RabbitMQ\npayment.process\npayment.refund\nevent.cancelled\nticket.notification"]
        end

        subgraph EXTERNAL["Services externes"]
            STRIPE["💳 Stripe API\npaiements\nremboursements"]
            SMTP["📮 SMTP\ngreg-dev.com\nenvoi emails"]
        end

        BACKUP["💾 tickets-backup\nAlpine cron\ntoutes les 12h\n4 derniers backups"]

        %% Flux client → infra
        CLIENT -->|"HTTP :8080"| NGINX
        NGINX --> GW1
        NGINX --> GW2

        %% Gateway → services
        GW1 -->|"reverse proxy"| AUTH
        GW1 -->|"reverse proxy"| USER
        GW1 -->|"reverse proxy"| EVENT
        GW1 -->|"reverse proxy"| TICKETS
        GW2 -->|"reverse proxy"| AUTH
        GW2 -->|"reverse proxy"| USER
        GW2 -->|"reverse proxy"| EVENT
        GW2 -->|"reverse proxy"| TICKETS

        %% Auth ↔ User
        AUTH -->|"POST /api/users\nà l'inscription"| USER
        AUTH -->|"GET /role\nGET /stripe\nau login"| USER

        %% Services → DBs
        AUTH --- AUTHDB
        USER --- USERDB
        NOTIF --- NOTIFDB
        EVENT --- EVENTDB
        TICKETS --- TICKETSDB

        %% Tickets → RabbitMQ
        TICKETS -->|"publish"| RABBIT
        RABBIT -->|"consume"| WORKER
        WORKER --- TICKETSDB

        %% Worker → Stripe
        WORKER -->|"charge / refund"| STRIPE

        %% RabbitMQ → Notification
        RABBIT -->|"ticket.notification"| NOTIF
        NOTIF -->|"sendMail"| SMTP

        %% Backup
        TICKETSDB -->|"hot backup"| BACKUP

        %% Event cancelled → tickets
        EVENT -->|"event.cancelled"| RABBIT

        %% User → Stripe (création compte)
        USER -->|"create customer"| STRIPE

'''
