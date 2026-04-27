from fastapi import APIRouter, UploadFile, Depends
from sqlalchemy.orm import Session

from app.core.response import SuccessResponse, success_response
from app.db.dependencies import get_db
from .service import JobService
from .schema import JobStatusResponse, JobResultResponse, UploadResponse, JobListItem
from app.workers.job_worker import process_csv_job
from fastapi.responses import FileResponse
from typing import List

router = APIRouter()


@router.post(
    "/upload",
    response_model=SuccessResponse[UploadResponse]
)
async def upload_file(
    file: UploadFile,
    db: Session = Depends(get_db)
):
    """
    Upload a CSV file and create a background processing job using celery.
    """
    job_id = await JobService.create_upload_job(file, db)

    # start background processing with celery
    process_csv_job.delay(job_id)

    return success_response(
        data={"jobId": job_id},
        message="File uploaded successfully"
    )


@router.get(
    "/status/{job_id}",
    response_model=SuccessResponse[JobStatusResponse]
)
def get_job_status(
    job_id: str,
    db: Session = Depends(get_db)
):
    """
    Get job status.
    """
    data = JobService.get_job_status(job_id, db)

    return success_response(
        data=data,
        message="Job status retrieved"
    )


@router.get("/result/{job_id}")
def get_job_result(job_id: str, db: Session = Depends(get_db)):
    """
    Download output CSV file for a completed job showing status.
    """

    job = JobService.get_validated_job_for_result(job_id, db)

    return FileResponse(
        path=job.output_file_path,
        filename=f"job_{job_id}.csv",
        media_type="text/csv"
    )

@router.get(
    "",
    response_model=SuccessResponse[List[JobListItem]]
)
def get_jobs(db: Session = Depends(get_db)):
    """
    Get all jobs.
    """
    data = JobService.list_jobs(db)

    return success_response(
        data=data,
        message="Jobs fetched successfully"
    )