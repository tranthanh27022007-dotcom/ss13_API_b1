from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime

import models
import schemas
from database import get_db

router = APIRouter(
    prefix="/menu-items",
    tags=["Menu Items"]
)



def api_response(status_code, message, error, data, path):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

@router.post("")
def create_menu_item(
    menu: schemas.MenuItemCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    try:

        existed = db.query(models.MenuItem).filter(
            models.MenuItem.dish_code == menu.dish_code
        ).first()

        if existed:
            return JSONResponse(
                status_code=400,
                content=api_response(
                    400,
                    "Dish code already exists",
                    "Bad Request",
                    None,
                    request.url.path
                )
            )

        item = models.MenuItem(**menu.model_dump())

        db.add(item)
        db.commit()
        db.refresh(item)

        return JSONResponse(
            status_code=201,
            content=api_response(
                201,
                "Thêm món ăn thành công",
                None,
                schemas.MenuItemResponse.model_validate(item).model_dump(),
                request.url.path
            )
        )

    except SQLAlchemyError:
        db.rollback()

        return JSONResponse(
            status_code=500,
            content=api_response(
                500,
                "Internal Server Error",
                "Database Error",
                None,
                request.url.path
            )
        )

@router.get("")
def get_all_menu_items(
    request: Request,
    db: Session = Depends(get_db)
):

    items = db.query(models.MenuItem).all()

    data = [
        schemas.MenuItemResponse.model_validate(item).model_dump()
        for item in items
    ]

    return api_response(
        200,
        "Lấy danh sách món ăn thành công",
        None,
        data,
        request.url.path
    )

@router.get("/{item_id}")
def get_menu_item(
    item_id: int,
    request: Request,
    db: Session = Depends(get_db)
):

    item = db.query(models.MenuItem).filter(
        models.MenuItem.id == item_id
    ).first()

    if not item:
        return JSONResponse(
            status_code=404,
            content=api_response(
                404,
                "Menu item not found",
                "Not Found",
                None,
                request.url.path
            )
        )

    return api_response(
        200,
        "Lấy thông tin món ăn thành công",
        None,
        schemas.MenuItemResponse.model_validate(item).model_dump(),
        request.url.path
    )

@router.put("/{item_id}")
def update_menu_item(
    item_id: int,
    menu: schemas.MenuItemUpdate,
    request: Request,
    db: Session = Depends(get_db)
):
    try:

        item = db.query(models.MenuItem).filter(
            models.MenuItem.id == item_id
        ).first()

        if not item:
            return JSONResponse(
                status_code=404,
                content=api_response(
                    404,
                    "Menu item not found",
                    "Not Found",
                    None,
                    request.url.path
                )
            )

        if menu.dish_code is not None:
            existed = db.query(models.MenuItem).filter(
                models.MenuItem.dish_code == menu.dish_code,
                models.MenuItem.id != item_id
            ).first()

            if existed:
                return JSONResponse(
                    status_code=400,
                    content=api_response(
                        400,
                        "Dish code already exists",
                        "Bad Request",
                        None,
                        request.url.path
                    )
                )

        update_data = menu.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(item, key, value)

        db.commit()
        db.refresh(item)

        return JSONResponse(
            status_code=200,
            content=api_response(
                200,
                "Cập nhật món ăn thành công",
                None,
                schemas.MenuItemResponse.model_validate(item).model_dump(),
                request.url.path
            )
        )

    except SQLAlchemyError:
        db.rollback()

        return JSONResponse(
            status_code=500,
            content=api_response(
                500,
                "Internal Server Error",
                "Database Error",
                None,
                request.url.path
            )
        )

@router.delete("/{item_id}")
def delete_menu_item(
    item_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    try:

        item = db.query(models.MenuItem).filter(
            models.MenuItem.id == item_id
        ).first()

        if not item:
            return JSONResponse(
                status_code=404,
                content=api_response(
                    404,
                    "Menu item not found",
                    "Not Found",
                    None,
                    request.url.path
                )
            )

        db.delete(item)
        db.commit()

        return JSONResponse(
            status_code=200,
            content=api_response(
                200,
                "Xóa món ăn thành công",
                None,
                None,
                request.url.path
            )
        )

    except SQLAlchemyError:
        db.rollback()

        return JSONResponse(
            status_code=500,
            content=api_response(
                500,
                "Internal Server Error",
                "Database Error",
                None,
                request.url.path
            )
        )