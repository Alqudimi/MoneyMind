from fastapi import FastAPI
from router import api_router
from utils.logger import logger

app = FastAPI(
    title="Smart Personal Finance Manager API - V6.0",
    description="نظام إدارة مالية ذكي متكامل مع دعم الأتمتة والذكاء الاصطناعي والتقارير المتقدمة",
    version="6.0.0"
)

# تضمين جميع الموجهات من وحدة router
app.include_router(api_router)

@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to Smart Personal Finance Manager API",
        "version": "6.0.0",
        "status": "running",
        "documentation": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Smart Finance Manager API...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
