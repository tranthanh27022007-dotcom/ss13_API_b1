from fastapi import FastAPI

from database import engine
from models import Base
from routers.menu_item import router

# Tạo bảng trong database nếu chưa tồn tại
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Menu Items API",
    description="API quản lý danh mục món ăn",
    version="1.0.0"
)

# Đăng ký router
app.include_router(router)


@app.get("/")
def home():
    return {
        "statusCode": 200,
        "message": "Menu Items API is running",
        "error": None,
        "data": None,
        "path": "/",
        "timestamp": None
    }