from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from itertools import combinations

app = FastAPI(title="SmartLoad Optimizer")

# Data Models
class Truck(BaseModel):
    id: str
    max_weight_lbs: int
    max_volume_cuft: int

class Order(BaseModel):
    id: str
    payout_cents: int
    weight_lbs: int
    volume_cuft: int
    origin: str
    destination: str
    pickup_date: str
    delivery_date: str
    is_hazmat: bool

class OptimizeRequest(BaseModel):
    truck: Truck
    orders: List[Order]

class OptimizeResponse(BaseModel):
    truck_id: str
    selected_order_ids: List[str]
    total_payout_cents: int
    total_weight_lbs: int
    total_volume_cuft: int
    utilization_weight_percent: float
    utilization_volume_percent: float

# Health Check
@app.get("/health")
def health_check():
    return {"status": "healthy"}

# Main Optimization Endpoint
@app.post("/api/v1/load-optimizer/optimize", response_model=OptimizeResponse)
def optimize_load(request: OptimizeRequest):
    truck = request.truck
    orders = request.orders
    
    if not orders:
        return OptimizeResponse(
            truck_id=truck.id,
            selected_order_ids=[],
            total_payout_cents=0,
            total_weight_lbs=0,
            total_volume_cuft=0,
            utilization_weight_percent=0.0,
            utilization_volume_percent=0.0
        )
    
    # Find compatible orders (same route)
    if orders:
        first_route = (orders[0].origin, orders[0].destination)
        compatible_orders = [
            o for o in orders 
            if (o.origin, o.destination) == first_route
        ]
    else:
        compatible_orders = []
    
    # Find best combination
    best_combo = []
    max_payout = 0
    
    # Try all possible combinations
    for r in range(len(compatible_orders), 0, -1):
        for combo in combinations(compatible_orders, r):
            # Check weight and volume constraints
            total_weight = sum(o.weight_lbs for o in combo)
            total_volume = sum(o.volume_cuft for o in combo)
            
            if total_weight > truck.max_weight_lbs or total_volume > truck.max_volume_cuft:
                continue
            
            # Check hazmat compatibility
            hazmat_orders = [o for o in combo if o.is_hazmat]
            if hazmat_orders and len(hazmat_orders) != len(combo):
                continue  # Can't mix hazmat with non-hazmat
            
            # Calculate payout
            total_payout = sum(o.payout_cents for o in combo)
            
            if total_payout > max_payout:
                max_payout = total_payout
                best_combo = combo
    
    # Calculate results
    if best_combo:
        total_weight = sum(o.weight_lbs for o in best_combo)
        total_volume = sum(o.volume_cuft for o in best_combo)
        
        return OptimizeResponse(
            truck_id=truck.id,
            selected_order_ids=[o.id for o in best_combo],
            total_payout_cents=max_payout,
            total_weight_lbs=total_weight,
            total_volume_cuft=total_volume,
            utilization_weight_percent=round(total_weight / truck.max_weight_lbs * 100, 2),
            utilization_volume_percent=round(total_volume / truck.max_volume_cuft * 100, 2)
        )
    else:
        return OptimizeResponse(
            truck_id=truck.id,
            selected_order_ids=[],
            total_payout_cents=0,
            total_weight_lbs=0,
            total_volume_cuft=0,
            utilization_weight_percent=0.0,
            utilization_volume_percent=0.0
        )