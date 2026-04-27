# CSV Processor

## Project Overview

This repository implements a full-stack CSV processing system built as a job assignment submission. Users upload CSV files through a React + Vite frontend, and the backend processes each file asynchronously with Celery. The system tracks job lifecycle states (`queued`, `processing`, `done`, `failed`) and reports row-level progress until the validated CSV file is ready for download.

## Features

- Upload CSV files and receive a job ID immediately
- Asynchronous background processing using Celery and Redis
- Real-time job polling from the frontend every 2 seconds
- Progress tracking for processed rows vs total rows
- Validation of each row for required fields, date format, and numeric amounts
- Graceful handling of malformed CSV files and missing headers
- Duplicate upload prevention via SHA-256 file hashing
- Download of validated processed CSV from `processed/`
- Persistent job state in PostgreSQL

## Tech Stack

**Backend**

- FastAPI
- PostgreSQL
- SQLAlchemy + Alembic
- Celery with Redis
- Docker & Docker Compose

**Frontend**

- React with Vite
- Tailwind CSS
- Axios

## Project Structure

- `backend/`
  - `app/main.py` - FastAPI app and middleware setup
  - `app/api/v1/` - API router, job routes, and health routes
  - `app/api/v1/jobs/service.py` - upload job creation, status reporting, duplicate detection
  - `app/workers/job_worker.py` - Celery task that processes CSV input, updates progress, writes output
  - `app/utils/csv_parser.py` - CSV validation, normalization, and output writing
  - `app/db/models/job.py` - job state model for PostgreSQL
  - `docker-compose.yml` - local orchestration for API, DB, Redis, Celery worker, and Flower
  - `docker/Dockerfile.api` - backend container build recipe

- `frontend/`
  - `src/App.jsx` - page layout
  - `src/components/UploadForm.jsx` - file upload UI and job creation
  - `src/components/JobList.jsx` - polling job list, progress bars, error display, download button

- `uploads/` - incoming CSV uploads stored on disk
- `processed/` - validated output CSV files written by Celery worker

## How to Run

### Backend (Docker)

From the `backend/` directory:

```bash
cd backend
docker compose up --build
```

This starts:

- FastAPI backend on `http://localhost:8000`
- PostgreSQL on `localhost:5432`
- Redis on `localhost:6379`
- Celery worker processing jobs in the background
- You can monitor background jobs via Flower: `http://localhost:5555`

### Run Database Migrations

```bash
docker compose exec api alembic upgrade head
```

### Frontend (Separate)

From the `frontend/` directory:

```bash
cd frontend
npm install
npm run dev
```

Then open the development URL shown in the terminal, typically `http://localhost:5173`.

## API Endpoints

### `POST /api/v1/jobs/upload`

Upload a CSV file and create a new processing job.

- Request: multipart form with `file`
- Response: `{ data: { jobId } }`

### `GET /api/v1/jobs`

Fetch all jobs with current status, progress, and optional summary.

### `GET /api/v1/jobs/status/{job_id}`

Fetch status and progress for a specific job ID.

### `GET /api/v1/jobs/result/{job_id}`

Download the processed CSV for a completed job.

## How It Works

1. User uploads a CSV from the frontend.
2. Backend saves the file to `uploads/`, computes SHA-256 hash, and checks for duplicates.
3. A `Job` record is created in PostgreSQL with `status="queued"`.
4. The backend immediately returns the `jobId`.
5. Celery worker picks up the task and updates job state to `processing`.
6. Worker counts total rows, validates each row, and writes output to `processed/job_{jobId}.csv`.
7. Progress updates are persisted periodically so the frontend can poll and display row progress.
8. On completion, the job status becomes `done`; if any failure occurs, `failed` is recorded with an error message.

## Key Design Decisions

- **Async processing**: Celery decouples uploads from CPU-bound CSV validation, enabling scalable background work.
- **Polling**: Frontend polls `/api/v1/jobs` every 2 seconds for status updates, keeping UI responsive without complex websockets.
- **Disk-backed storage**: Uploaded and processed files are stored locally in `uploads/` and `processed/`, which fits the scope of the assignment and simplifies file serving.
- **Duplicate detection**: SHA-256 hash on upload avoids reprocessing identical CSV files.
- **Progress tracking**: Job records maintain `processed_rows`, `total_rows`, `valid_rows`, and `invalid_rows` for transparent job monitoring.

## Error Handling Strategy

- Invalid file uploads are rejected early if the extension is not `.csv`.
- `count_total_rows` raises a clear error for missing headers.
- Row validation handles malformed rows by marking them invalid rather than aborting the whole job.
- Worker exceptions set job status to `failed` and persist the error message for frontend display.
- Result download endpoint returns proper HTTP errors for missing jobs, incomplete jobs, and failed jobs.

## Assumptions

- Uploaded files are UTF-8 encoded CSVs.
- CSVs include a header row with `date`, `description`, and `amount`.
- Amount values may include currency symbols or quotes and should be normalized to numeric form.
- Duplicate detection is based on file content hash, not on file name.
- This project runs in development mode with local disk storage and Docker Compose.

## What I Would Improve With More Time

- Add production-ready file storage support (S3 / object storage).
- Implement websocket or SSE updates instead of polling.
- Add user authentication and per-user job isolation.
- Harden CSV encoding detection and support non-UTF-8 inputs.
- Add automated integration tests for API upload/status/result flows.
- Add upload retry / resume support for very large CSVs.

## Testing Notes

- The frontend is exercised by uploading CSV files and verifying that jobs appear in the list.
- The backend supports repeat uploads: duplicate file hashes return an existing job ID.
- Validation is tested by rows with invalid dates, missing required fields, and malformed numeric amounts.
- Failed jobs surface an `error` message in the job list and prevent download until fixed.

## Challenges Faced

- Ensuring reliable progress updates from a Celery worker while minimizing database commits.
- Handling real-world CSV issues like missing headers, unexpected characters, and non-standard numeric formatting.
- Keeping the architecture modular: API routes, service layer, Celery tasks, and utilities are separated for maintainability.
- Coordinating Docker Compose services so the API, worker, Redis, and database can start together cleanly.
- Handling encoding issues such as Unicode minus characters (âˆ’) in numeric fields
