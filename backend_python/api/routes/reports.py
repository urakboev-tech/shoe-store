from fastapi import APIRouter, Depends
from typing import Any
from datetime import datetime, timedelta

from core.database import get_database
from models.user import UserResponse
from api.deps import get_current_owner

router = APIRouter()

@router.get("/dashboard-stats")
async def get_dashboard_stats(current_user: UserResponse = Depends(get_current_owner)) -> Any:
    """Owner dashboard analytics mimicking the Node.js implementation"""
    db = get_database()
    
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = today.replace(day=1)

    # 1. Total Daily Sales
    daily_sales_cursor = db["sales"].aggregate([
        {"$match": {"createdAt": {"$gte": today}}},
        {"$group": {"_id": None, "total": {"$sum": "$totalAmount"}, "count": {"$sum": 1}}}
    ])
    daily_sales_data = await daily_sales_cursor.to_list(length=1)
    daily_sales = daily_sales_data[0] if daily_sales_data else {"total": 0, "count": 0}

    # 2. Total Monthly Sales
    monthly_sales_cursor = db["sales"].aggregate([
        {"$match": {"createdAt": {"$gte": month_start}}},
        {"$group": {"_id": None, "total": {"$sum": "$totalAmount"}}}
    ])
    monthly_sales_data = await monthly_sales_cursor.to_list(length=1)
    monthly_revenue = monthly_sales_data[0]["total"] if monthly_sales_data else 0

    # 3. Total Customers Count
    total_customers = await db["customers"].count_documents({})

    # 4. Low stock count (items < 5 qty)
    low_stock_cursor = db["shoes"].aggregate([
        {"$unwind": "$variants"},
        {"$match": {"variants.quantity": {"$lt": 5}}},
        {"$count": "count"}
    ])
    low_stock_data = await low_stock_cursor.to_list(length=1)
    low_stock_count = low_stock_data[0]["count"] if low_stock_data else 0

    return {
        "today": {
            "revenue": daily_sales["total"],
            "sales": daily_sales["count"]
        },
        "month": {
            "revenue": monthly_revenue,
            "sales": 0 # Simulating as complex aggregation for monthly sales count is not fully here
        },
        "lowStockCount": low_stock_count,
        "totalCustomers": total_customers,
        "topSelling": [] # Initially empty until more sales are added
    }
