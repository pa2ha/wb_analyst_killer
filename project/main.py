# main.py
from fastapi import FastAPI
import uvicorn
from Users.router import router as users_router
from JWT.router import router as jwt_router
from Users.router import router_report as report_router
from Users.router import edit_router, router_orders, router_sales
from fastapi_pagination import add_pagination

app = FastAPI()
add_pagination(app)

app.include_router(users_router, prefix="/api/users", tags=["Пользователи"])
app.include_router(edit_router, prefix="/api/edit", tags=["Пользователи-изменение"])
app.include_router(report_router, prefix="/api/reports", tags=["Отчёты"])
app.include_router(router_orders, prefix="/api/orders", tags=["Заказы"])
app.include_router(router_sales, prefix="/api/sales", tags=["Продажи"])
app.include_router(jwt_router, prefix="/api/JWT", tags=["JWT"])

if __name__ == "__main__":
    uvicorn.run('main:app', reload=True)
