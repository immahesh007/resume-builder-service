import logging

import aioboto3
from fastapi import HTTPException

from core.config import settings

logger = logging.getLogger(__name__)

_session = aioboto3.Session(
    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
    region_name=settings.AWS_REGION,
)

PRESIGN_EXPIRY_SECONDS = 3600


async def upload_and_presign(pdf_bytes: bytes, user_id: str, resume_id: str) -> str:
    s3_key = f"resumes/{user_id}/{resume_id}.pdf"
    try:
        async with _session.client("s3") as s3:
            await s3.put_object(
                Bucket=settings.S3_BUCKET_NAME,
                Key=s3_key,
                Body=pdf_bytes,
                ContentType="application/pdf",
            )
            logger.info("Uploaded %d bytes to s3://%s/%s", len(pdf_bytes), settings.S3_BUCKET_NAME, s3_key)
            presigned_url: str = await s3.generate_presigned_url(
                "get_object",
                Params={"Bucket": settings.S3_BUCKET_NAME, "Key": s3_key},
                ExpiresIn=PRESIGN_EXPIRY_SECONDS,
            )
    except Exception as exc:
        logger.error("S3 operation failed for key=%s: %s", s3_key, exc)
        raise HTTPException(
            status_code=502,
            detail={"detail": "S3 upload failed", "error": str(exc)},
        )
    return presigned_url
