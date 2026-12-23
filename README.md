# Contact Manager Mini Project

A Flask + SQLite contact manager with CRUD, search, phone validation, Docker, and GitHub Actions publishing to Docker Hub.

## Run locally (Windows PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again.

## Build and run with Docker

```powershell
docker build -t contact-manager:v1 .
docker run -d --name contact-app -p 5000:5000 -v contact-data:/data contact-manager:v1
```

Open http://localhost:5000

To stop/remove the container:

```powershell
docker stop contact-app
docker rm contact-app
```

The named Docker volume `contact-data` keeps the SQLite database when the container is replaced.

## GitHub Actions → Docker Hub

1. Create a Docker Hub repository named `contact-manager`.
2. In GitHub, open your repository → Settings → Secrets and variables → Actions.
3. Add repository secrets:
   - `DOCKERHUB_USERNAME`: your Docker Hub username
   - `DOCKERHUB_TOKEN`: a Docker Hub access token (not your password)
4. Push to the `main` branch. The workflow builds and publishes `latest` and a commit-SHA tag.

## Important

- Change `SECRET_KEY` to a long random value before deploying publicly.
- This is a learning/demo project. Add authentication, CSRF protection, and production server configuration before exposing it to the public internet.
