from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.database import connect_to_mongo, close_mongo_connection
import uvicorn

app = FastAPI(title="Shoe Store POS System API", version="1.0.0")

# CORS middleware for giving React access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_db_client():
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_mongo_connection()

@app.get("/")
def read_root():
    return {"message": "Welcome to Shoe Store POS API (Python)"}

from api.routes import auth, brands, shoes, customers, sales, reports
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(brands.router, prefix="/api/brands", tags=["brands"])
app.include_router(shoes.router, prefix="/api/shoes", tags=["shoes"])
app.include_router(customers.router, prefix="/api/customers", tags=["customers"])
app.include_router(sales.router, prefix="/api/sales", tags=["sales"])
app.include_router(reports.router, prefix="/api/reports", tags=["reports"])

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=5000, reload=True)
