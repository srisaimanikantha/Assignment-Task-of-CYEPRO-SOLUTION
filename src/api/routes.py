from fastapi import APIRouter
from src.models import Event, Decision
from src.core.pipeline import evaluate_event

router = APIRouter()

@router.post("/v1/events", response_model=Decision, status_code=202)
async def ingest_event(event: Event):
    # In a real system, this would push to Kafka and exit. 
    # For this demo, we run the evaluation synchronously and immediately return the result to easily visualize what happened.
    decision = evaluate_event(event)
    return decision
