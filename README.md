# Image Insertion Docker Demo

An isolated Docker lab for demonstrating OWASP ModSecurity Core Rule Set (CRS) protection in front of a deliberately vulnerable Flask application.

[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0.3-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![ModSecurity](https://img.shields.io/badge/OWASP-ModSecurity%20CRS-orange)](https://coreruleset.org/)

> [!WARNING]
> This project intentionally contains vulnerable code, including command injection, SQL injection, and reflected XSS.
> **Run it only in an isolated local environment. Do not deploy it to the internet or a production network.**

## Architecture

```mermaid
flowchart LR
    User[Security Tester] -->|HTTP :8080| WAF["ModSecurity CRS<br/>Nginx WAF"]
    WAF -->|Allowed requests| App["Flask Target<br/>Python 3.11"]
    WAF -->|Blocked requests| User
    App -->|In-memory SQLite| DB[(Users Database)]

    subgraph Lab Network
        WAF
        App
        DB
    end
```

The lab exposes only the WAF on port `8080`. The vulnerable Flask application is accessible internally through Docker network `lab-network` and listens on port `8000`.

| Component | Container | Role |
|---|---|---|
| OWASP ModSecurity CRS | `blue-waf-shield` | Inspects requests and proxies allowed traffic |
| Flask application | `vulnerable-target` | Provides intentionally vulnerable endpoints |
| Lab network | `lab-network` | Isolates containers using a bridge network |

## Security Demonstrations

| Vulnerability | Example endpoint | Demonstrates |
|---|---|---|
| Reflected XSS | `/xss?name=<script>alert(1)</script>` | Unescaped template content |
| Command Injection | `/ping?ip=127.0.0.1;id` | Unsafe system command construction |
| SQL Injection | `/search?user=admin' OR '1'='1` | Unsanitized SQL query concatenation |

The in-memory SQLite database is seeded with a synthetic flag:

```text
FLAG{MODSEC_SHIELD_DEFENSE}
```

## Prerequisites

- Docker Engine 20.10 or newer
- Docker Compose v2
- A local terminal
- Optional: `curl`

Verify Docker:

```bash
docker --version
docker compose version
```

## Quick Start

Clone the repository:

```bash
git clone https://github.com/itisFAHIM/image-insertion-docker-demo.git
cd image-insertion-docker-demo
```

Build and start the lab:

```bash
docker compose up --build
```

Open:

```text
http://localhost:8080
```

To run in detached mode:

```bash
docker compose up --build -d
```

## Basic Testing

Test the Flask application's home page through the WAF:

```bash
curl http://localhost:8080/
```

Test the reflected XSS route:

```bash
curl "http://localhost:8080/xss?name=Student"
```

Test SQL injection:

```bash
curl "http://localhost:8080/search?user=admin'%20OR%20'1'='1"
```

Test command injection:

```bash
curl "http://localhost:8080/ping?ip=127.0.0.1"
```

## WAF Testing

A request should return a `403 Forbidden` response when CRS detects malicious input.

For example:

```bash
curl -i "http://localhost:8080/xss?name=<script>alert(1)</script>"
```

SQL injection:

```bash
curl -i "http://localhost:8080/search?user=admin'%20OR%20'1'='1"
```

Command injection:

```bash
curl -i "http://localhost:8080/ping?ip=127.0.0.1;id"
```

## WAF Configuration

The compose configuration enables CRS at paranoia level `1`:

```yaml
environment:
  - PARANOIA=1
  - ANOMALY_INBOUND=5
  - ANOMALY_OUTBOUND=4
  - BACKEND=http://vulnerable-app:8000
```

| Setting | Purpose |
|---|---|
| `PARANOIA=1` | Enables a lower CRS strictness level |
| `ANOMALY_INBOUND=5` | Blocks requests reaching the inbound anomaly threshold |
| `ANOMALY_OUTBOUND=4` | Detects suspicious responses from the backend |
| `BACKEND=...` | Proxies approved traffic to the Flask container |

## Container Management

View running containers:

```bash
docker compose ps
```

Follow logs:

```bash
docker compose logs -f
```

Restart the services:

```bash
docker compose restart
```

Rebuild after changing application code:

```bash
docker compose up --build
```

Stop the lab:

```bash
docker compose down
```

Remove the containers and lab network:

```bash
docker compose down --volumes --remove-orphans
```

## Local Development

Build the application image separately:

```bash
docker build -t vulnerable-flask ./app
```

Run it without the WAF:

```bash
docker run --rm -p 8000:8000 vulnerable-flask
```

Access it at:

```text
http://localhost:8000
```

> Running the application directly bypasses ModSecurity. This is useful for controlled debugging but should not be used outside the isolated lab.

## Project Structure

```text
.
├── app
│   ├── app.py              # Deliberately vulnerable Flask application
│   ├── Dockerfile          # Python and Gunicorn container definition
│   └── requirements.txt    # Flask and Gunicorn dependencies
└── docker-compose.yml      # WAF and application orchestration
```

## Flask Application

The Flask service uses Gunicorn with two workers:

```text
gunicorn -w 2 -b 0.0.0.0:8000 app:app
```

Dependencies:

- Flask `3.0.3`
- Gunicorn `22.0.0`

The container is based on `python:3.11-slim` and includes `iputils-ping` for the command injection demonstration.

## Troubleshooting

### Port 8080 is already in use

Inspect the port:

```bash
docker ps
sudo lsof -i :8080
```

If another service uses port `8080`, update the port mapping in `docker-compose.yml`:

```yaml
ports:
  - "8081:80"
```

Then access:

```text
http://localhost:8081
```

### The application cannot be reached

Check container status:

```bash
docker compose ps
docker compose logs waf
docker compose logs vulnerable-app
```

Rebuild everything:

```bash
docker compose down
docker compose up --build
```

### Docker permission denied

On Linux, ensure Docker is running and that your user has permission to access it:

```bash
sudo systemctl status docker
```

Alternatively, run Docker commands with `sudo`.

## Security Notice

This repository exists for defensive security education and WAF demonstration. The application is intentionally insecure:

- User input is interpolated into HTML templates.
- Shell commands are constructed from request parameters.
- SQL statements are created through string concatenation.
- The database and application contain a synthetic flag.

Do not copy these implementation patterns into production applications.

## License

No license is currently specified. Add a license before adopting or redistributing the project beyond personal educational use.
