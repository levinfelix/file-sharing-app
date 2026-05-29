# Containerized File Sharing Platform (MVP)

A simple, secure file sharing application where users can upload files and receive a downloadable share link that expires after 24 hours. 

## Features
- Upload files via drag & drop or file browser.
- Real-time upload progress indicator.
- Secure, UUID-based file storage.
- Download links expire after 24 hours.
- Download counters tracked in the database.
- Fully containerized using Docker and Docker Compose.

## Architecture
- **Frontend**: Vanilla HTML, CSS, JS
- **Backend**: Python FastAPI
- **Database**: PostgreSQL
- **Web Server / Reverse Proxy**: Nginx

## Prerequisites
- Docker
- Docker Compose

## Setup and Running Locally

1. Open a terminal in the project directory (`file-sharing-app`).
2. Build and start the containers using Docker Compose:

   ```bash
   docker compose up --build
   ```

   *Note: On the first run, it will build the custom Docker images for the database, backend, and frontend proxy.*

3. Open your browser and navigate to `http://localhost`.

4. To stop the application:

   ```bash
   docker compose down
   ```
