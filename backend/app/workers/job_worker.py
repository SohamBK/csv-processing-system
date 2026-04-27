import os
import logging
from datetime import datetime

from fastapi import HTTPException
from app.queue.celery_app import celery
from app.db.session import SessionLocal
from app.db.models.job import Job
from app.utils.csv_parser import count_total_rows, process_csv_file

logger = logging.getLogger(__name__)

PROCESSED_DIR = os.path.join(os.getcwd(), "processed")
BATCH_SIZE = 10


@celery.task(bind=True)
def process_csv_job(self, job_id: str):
    db = SessionLocal()

    try:
        logger.info("Starting CSV processing for job %s", job_id)

        #Fetch job
        job = db.query(Job).filter(Job.id == job_id).first()

        if not job:
            logger.error("Job %s not found in database", job_id)
            return {"status": "failed", "error": "Job not found"}

        #Validate file exists
        if not os.path.exists(job.file_path):
            logger.error("File not found for job %s: %s", job_id, job.file_path)
            job.status = "failed"
            job.error_message = "Input file not found"
            db.commit()
            return {"status": "failed", "error": "File not found"}

        #Count total rows
        try:
            total_rows = count_total_rows(job.file_path)
            logger.info("Total rows for job %s: %d", job_id, total_rows)

            job.total_rows = total_rows
            job.processed_rows = 0
            job.valid_rows = 0
            job.invalid_rows = 0
            job.status = "processing"
            db.commit()

        except Exception as e:
            logger.error("Error counting rows for job %s: %s", job_id, str(e))
            job.status = "failed"
            job.error_message = str(e)[:500]
            db.commit()
            return {"status": "failed", "error": str(e)}

        #Prepare output
        os.makedirs(PROCESSED_DIR, exist_ok=True)

        output_file_path = os.path.join(PROCESSED_DIR, f"job_{job_id}.csv")

        def update_progress(processed, valid, invalid):
            job.processed_rows = processed
            job.valid_rows = valid
            job.invalid_rows = invalid

            if processed % (BATCH_SIZE * 2) == 0:
                db.commit()

            logger.info(
                "Job %s progress: %d/%d (valid: %d, invalid: %d)",
                job_id,
                processed,
                total_rows,
                valid,
                invalid
            )

        #Process CSV
        try:
            stats = process_csv_file(
                input_file_path=job.file_path,
                output_file_path=output_file_path,
                on_row_processed=update_progress,
                batch_size=BATCH_SIZE
            )

            job.status = "done"
            job.output_file_path = output_file_path
            job.processed_rows = stats["total"]
            job.valid_rows = stats["valid"]
            job.invalid_rows = stats["invalid"]
            job.error_message = None

            if hasattr(job, "completed_at"):
                job.completed_at = datetime.utcnow()

            db.commit()

            logger.info(
                "Job %s completed successfully. Output: %s",
                job_id,
                output_file_path
            )

            return {
                "status": "done",
                "output_file": output_file_path,
                "stats": stats
            }

        except Exception as e:
            logger.error("Error processing CSV for job %s: %s", job_id, str(e))

            job.status = "failed"
            job.error_message = str(e)[:500]
            db.commit()

            return {"status": "failed", "error": str(e)}

    except Exception as e:
        logger.error("Unexpected error in job %s: %s", job_id, str(e))
        db.rollback()
        return {"status": "failed", "error": str(e)}

    finally:
        db.close()
        logger.info("CSV processing task finished for job %s", job_id)

@celery.task(bind=True)
def simulate_long_task(self, duration: int):
    """
    for testing celery
    """
    import time
    logger.info("Starting long task simulation for %d seconds", duration)
    time.sleep(duration)
    logger.info("Long task simulation completed")
    return {"status": "completed", "duration": duration}