"""Main application entry point"""
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.responses import JSONResponse, PlainTextResponse
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
from api.bank_api import bank_routes, bank_service, branch_service
from api.customer_api import customer_routes, customer_service
from api.account_api import account_routes, account_service
from database.factory import close_database


async def homepage(request):
    return JSONResponse({
        "message": "Welcome to the Banking API",
        "version": "1.0.0",
        "docs": "/docs"
    })


async def not_found(request, exc):
    return JSONResponse({
        "error": "Not found",
        "message": "The requested resource was not found"
    }, status_code=404)


async def server_error(request, exc):
    return JSONResponse({
        "error": "Internal server error",
        "message": "An unexpected error occurred"
    }, status_code=500)


async def startup():
    """Initialize services on startup"""
    await bank_service.initialize()
    await branch_service.initialize()
    await customer_service.initialize()
    await account_service.initialize()


async def shutdown():
    """Clean up on shutdown"""
    await close_database()


routes = [
    Route("/", homepage),
    Mount("/banks", routes=bank_routes),
    Mount("/customers", routes=customer_routes),
    Mount("/accounts", routes=account_routes),
]

middleware = [
    Middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
]

exception_handlers = {
    404: not_found,
    500: server_error
}

app = Starlette(
    debug=True,
    routes=routes,
    middleware=middleware,
    exception_handlers=exception_handlers,
    on_startup=[startup],
    on_shutdown=[shutdown]
)