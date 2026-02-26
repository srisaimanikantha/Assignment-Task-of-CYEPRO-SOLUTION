# Notification Prioritization Engine Demo

This is a functional demo of the Notification Prioritization Engine architecture designed to handle high-throughput event ingestion and smart decision routing (NOW, LATER, NEVER).

## Architecture

- **FastAPI**: Handles high-throughput event ingestion.
- **Redis**: Serves as the high-speed state store for deduplication keys, rate limits, and alert fatigue counters.
- **Decision Engine**:
  1. Validates TTL.
  2. Exact Deduplication (via Redis).
  3. AI Near-Duplicate detection (mocked text similarity for demo purposes to avoid large ML model downloads).
  4. Alert Fatigue guards (hourly frequency caps).

## Getting Started

1. Start Redis:
   ```bash
   docker-compose up -d
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the FastAPI server:
   ```bash
   uvicorn src.main:app --reload
   ```
4. In another terminal, run the test script:
   ```bash
   python test_demo.py
   ```
