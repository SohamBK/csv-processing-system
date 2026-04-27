import os
import uuid
import hashlib
import logging
from fastapi import UploadFile
from sqlalchemy.orm import Session
from app.db.models.job import Job
from fastapi import HTTPException


logger = logging.getLogger(__name__)

UPLOAD_DIR = "uploads"


class JobService:
    @staticmethod
    async def create_upload_job(file: UploadFile, db: Session) -> str:
        logger.info("File upload started: %s", file.filename)

        if not file.filename.endswith(".csv"):
            raise ValueError("Only CSV files are allowed")

        job_id = str(uuid.uuid4())

        os.makedirs(UPLOAD_DIR, exist_ok=True)

        original_name = os.path.basename(file.filename)
        safe_filename = f"{job_id}_{original_name}"
        file_path = os.path.join(UPLOAD_DIR, safe_filename)

        hasher = hashlib.sha256()

        with open(file_path, "wb") as buffer:
            while chunk := await file.read(1024 * 1024):
                buffer.write(chunk)
                hasher.update(chunk)

        file_hash = hasher.hexdigest()

        # Check if a job with the same file hash already exists to prevent duplicate processing
        existing_job = db.query(Job).filter(Job.file_hash == file_hash).first()
        if existing_job:
            logger.info("Duplicate file detected, returning existing job")
            return existing_job.id

        job = Job(
            id=job_id,
            file_name=file.filename,
            file_path=file_path,
            file_hash=file_hash,
            status="queued"
        )

        db.add(job)
        db.commit()

        logger.info("Job created: %s", job_id)

        return job_id

    @staticmethod
    def get_job_status(job_id: str, db: Session) -> dict:
        logger.info("Status request for job %s", job_id)

        job = db.query(Job).filter(Job.id == job_id).first()

        if not job:
            logger.warning("Job %s not found", job_id)
            raise HTTPException(status_code=404, detail="Job not found")

        processed = job.processed_rows or 0
        total = job.total_rows or 0

        progress = {
            "processed": processed,
            "total": total
        }

        summary = None
        if job.status in ["done", "failed"]:
            summary = {
                "valid": job.valid_rows or 0,
                "invalid": job.invalid_rows or 0
            }

        logger.info(
            "Job status fetched | id=%s status=%s progress=%s/%s",
            job_id,
            job.status,
            processed,
            total
        )

        return {
            "jobId": job.id,
            "status": job.status,
            "progress": progress,
            "summary": summary
        }

    @staticmethod
    def get_validated_job_for_result(job_id: str, db: Session) -> Job:
        logger.info("Result request for job %s", job_id)

        job = db.query(Job).filter(Job.id == job_id).first()

        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        if job.status != "done":
            if job.status == "failed":
                error_msg = job.error_message or "Processing failed"
                raise HTTPException(
                    status_code=422,
                    detail=f"Job failed: {error_msg}"
                )
            else:
                raise HTTPException(
                    status_code=409,
                    detail="Job not completed yet"
                )

        if not job.output_file_path:
            raise HTTPException(
                status_code=500,
                detail="Output file path missing"
            )

        if not os.path.exists(job.output_file_path):
            raise HTTPException(
                status_code=500,
                detail="Output file not found on disk"
            )

        logger.info(
            "Job result ready | id=%s path=%s",
            job_id,
            job.output_file_path
        )

        return job
    
    @staticmethod
    def list_jobs(db: Session):
        logger.info("Fetching all jobs")

        jobs = (
            db.query(Job)
            .order_by(Job.created_at.desc())
            .all()
        )

        result = []

        for job in jobs:
            summary = None
            if job.status in ["done", "failed"]:
                summary = {
                    "valid": job.valid_rows,
                    "invalid": job.invalid_rows
                }

            result.append({
                "jobId": job.id,
                "status": job.status,
                "error": job.error_message,
                "progress": {
                    "processed": job.processed_rows,
                    "total": job.total_rows
                },
                "summary": summary
            })

        return result