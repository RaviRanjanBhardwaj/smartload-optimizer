# SmartLoad Optimization API

## Problem Statement
Optimizes truck load selection to maximize carrier revenue while respecting weight, volume, and compatibility constraints.

## Tech Stack
- Python 3.11
- FastAPI
- Docker

## How to Run

### Using Docker (Recommended)
```bash
# Clone the repository
git clone <your-repo-url>
cd smartload-optimizer

# Build and run
docker compose up --build
```

Service will be available at: `http://localhost:8080`

### Without Docker
```bash
# Install dependencies
pip install -r requirements.txt

# Run the service
uvicorn main:app --host 0.0.0.0 --port 8080
```

## API Endpoints

### Health Check
```bash
curl http://localhost:8080/health
```

### Optimize Load
```bash
curl -X POST http://localhost:8080/api/v1/load-optimizer/optimize \
  -H "Content-Type: application/json" \
  -d @sample-request.json
```

## Example Request
See `sample-request.json` for a complete example.

## Example Response
```json
{
  "truck_id": "truck-123",
  "selected_order_ids": ["ord-001", "ord-002"],
  "total_payout_cents": 430000,
  "total_weight_lbs": 30000,
  "total_volume_cuft": 2100,
  "utilization_weight_percent": 68.18,
  "utilization_volume_percent": 70.0
}
```

## Algorithm
Uses brute-force combination search with constraint checking:
- Weight and volume limits
- Route compatibility (same origin-destination)
- Hazmat segregation (cannot mix hazmat with non-hazmat)

## Performance
Optimized for up to 22 orders with < 800ms response time.