
import hashlib
import hmac
import logging

from fastapi import APIRouter, BackgroundTasks, Header, HTTPException, Request

from src.config import settings

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])

logger = logging.getLogger(__name__)


def process_customer_event(payload: bytes):
    """Process the event in the background."""
    logger.info("Customer event received: %s", payload.decode("utf-8"))


@router.post("/customer-events")
async def receive_customer_event(
    request: Request,
    background_tasks: BackgroundTasks,
    x_signature: str | None = Header(default=None, alias="X-Signature")
):
    raw_body = await request.body()

    if not x_signature:
        raise HTTPException(
            status_code=401,
            detail="Missing signature"
        )

    expected_signature = hmac.new(
        settings.webhook_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected_signature, x_signature):
        raise HTTPException(
            status_code=401,
            detail="Invalid signature"
        )

    background_tasks.add_task(process_customer_event, raw_body)

    return {"status": "accepted"}
