# BUILDING STAND ALONE API SERVICES WITH PYTHON AND STARLETTE : DEMONSTRATING OOP CONCEPTS IN REAL WORLD APPLICATIONS BY BUILDING A BANKING API

## 1. What is a Server?

A server is a program or device that provides services to other programs or devices, called clients. In web development, a server listens for incoming requests from clients (like web browsers), processes those requests, and sends back responses.

### Basic Server Concepts

**Request-Response Cycle**:
1. A client sends an HTTP request to a server
2. The server receives and processes the request
3. The server generates a response
4. The server sends the response back to the client

**Key Server Components**:
- **Listener**: Waits for incoming connections on a specific port
- **Router**: Determines which function should handle each request based on URL patterns
- **Handler**: Processes requests and generates responses
- **Middleware**: Intercepts requests/responses for additional processing

## 2. Introduction to Starlette

Starlette is a lightweight ASGI (Asynchronous Server Gateway Interface) framework/toolkit for building high-performance asyncio services in Python. It's designed to be fast, lightweight, and highly customizable.

### Key Features of Starlette

1. **ASGI Compliance**: Works with any ASGI server (like Uvicorn, Daphne)
2. **Async Support**: Built for Python's asyncio, enabling high concurrency
3. **Modular Design**: Pick and choose components you need
4. **Performance**: One of the fastest Python web frameworks
5. **WebSocket Support**: Built-in support for real-time communication

### How Starlette Works

```python
# Basic Starlette application structure
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

# 1. Define handler functions
async def homepage(request):
    return JSONResponse({"message": "Hello World"})

# 2. Define routes
routes = [
    Route("/", homepage),
]

# 3. Create the application
app = Starlette(routes=routes)
```

## 3. Deep Dive into Starlette Internals

### 3.1 ASGI (Asynchronous Server Gateway Interface)

ASGI is a spiritual successor to WSGI, designed to provide a standard interface between async-capable Python web servers and Python web applications.

**Key Concepts**:
- **Application Callable**: Takes scope, receive, and send parameters
- **Scope**: Contains information about the connection (HTTP, WebSocket, etc.)
- **Receive/Send**: Async functions for communication

```python
# ASGI application signature
async def app(scope, receive, send):
    assert scope['type'] == 'http'
    await send({
        'type': 'http.response.start',
        'status': 200,
        'headers': [
            [b'content-type', b'text/plain'],
        ],
    })
    await send({
        'type': 'http.response.body',
        'body': b'Hello, world!',
    })
```

### 3.2 Python AsyncIO Foundation

Starlette is built on Python's asyncio library, which provides infrastructure for writing single-threaded concurrent code using coroutines.

**Key Components**:
- **Event Loop**: Central executor that manages and distributes work
- **Coroutines**: Special functions that can be paused and resumed
- **Tasks**: Scheduled coroutines managed by the event loop
- **Futures**: Represent the result of an asynchronous operation

```python
import asyncio

# Coroutine function
async def fetch_data():
    await asyncio.sleep(1)  # Simulate async I/O
    return "Data fetched"

# Running the coroutine
async def main():
    task = asyncio.create_task(fetch_data())
    result = await task
    print(result)

# Starting the event loop
asyncio.run(main())
```

### 3.3 HTTP Protocol Implementation

Starlette handles HTTP protocol details including:
- Request parsing (headers, body, query parameters)
- Response formatting
- Status codes
- Content negotiation
- HTTP methods

**HTTP Request Components**:
- Method (GET, POST, PUT, DELETE, etc.)
- URL and path parameters
- Headers
- Query parameters
- Request body

**HTTP Response Components**:
- Status code
- Headers
- Response body
- Cookies

### 3.4 Routing System Internals

Starlette's routing system is built on pattern matching and is highly optimized:

```python
from starlette.routing import Route, Router

# Route compilation
route = Route("/users/{user_id:int}", user_detail_endpoint)

# The router compiles routes into efficient lookup structures
router = Router([
    Route("/", homepage),
    Route("/users", users_list),
    Route("/users/{user_id:int}", user_detail),
])
```

**Route Matching Process**:
1. Parse incoming URL
2. Match against compiled route patterns
3. Extract path parameters
4. Call the appropriate endpoint

### 3.5 Middleware Architecture

Starlette's middleware system is based on the decorator pattern:

```python
from starlette.middleware import Middleware

class CustomMiddleware:
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        # Pre-processing
        print("Before request")
        
        # Call the next middleware or application
        await self.app(scope, receive, send)
        
        # Post-processing
        print("After request")
```

**Middleware Execution Flow**:
```
Client → Middleware 1 → Middleware 2 → App → Middleware 2 → Middleware 1 → Client
```

### 3.6 Exception Handling System

Starlette provides a robust exception handling mechanism:

```python
from starlette.exceptions import HTTPException

async def custom_exception_handler(request, exc):
    if isinstance(exc, HTTPException):
        return JSONResponse(
            {"error": exc.detail},
            status_code=exc.status_code
        )
    return JSONResponse(
        {"error": "Internal server error"},
        status_code=500
    )

exception_handlers = {
    404: not_found_handler,
    500: server_error_handler,
    Exception: custom_exception_handler
}
```

## 4. Python Concepts Used in Starlette

### 4.1 Decorators and Metaprogramming

Starlette uses decorators extensively for endpoint definitions:

```python
# Decorator pattern
def require_auth(func):
    async def wrapper(request):
        if not request.headers.get("Authorization"):
            raise HTTPException(status_code=401)
        return await func(request)
    return wrapper

@require_auth
async def protected_endpoint(request):
    return JSONResponse({"message": "Access granted"})
```

### 4.2 Context Managers

Used for resource management:

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def database_transaction():
    # Setup
    transaction = begin_transaction()
    try:
        yield transaction
    finally:
        # Cleanup
        transaction.rollback()
```

### 4.3 Type Hints and Annotations

Starlette leverages Python's typing system:

```python
from typing import List, Dict, Optional
from starlette.requests import Request
from starlette.responses import Response

async def typed_endpoint(request: Request) -> Response:
    data: Dict[str, str] = await request.json()
    items: List[str] = data.get("items", [])
    count: Optional[int] = data.get("count")
    return JSONResponse({"processed": len(items)})
```

### 4.4 Dataclasses and Named Tuples

Used for structured data:

```python
from dataclasses import dataclass
from typing import NamedTuple

@dataclass
class User:
    id: int
    name: str
    email: str

class Address(NamedTuple):
    street: str
    city: str
    state: str
    zip_code: str
```

## 5. Supporting Libraries and Modules

### 5.1 Uvicorn (ASGI Server)

Uvicorn is the ASGI server that runs Starlette applications:

```python
# How Uvicorn integrates with Starlette
import uvicorn
from starlette.applications import Starlette

app = Starlette()

# Uvicorn serves the ASGI application
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
```

**Key Features**:
- Built on uvloop (faster event loop)
- httptools for HTTP parsing
- WebSocket support
- Process management

### 5.2 HTTP Libraries

Starlette uses efficient HTTP libraries:

- **httptools**: Ultra-fast HTTP parsing
- **websockets**: WebSocket protocol implementation
- **requests**: HTTP client (for outgoing requests)

### 5.3 Serialization Libraries

- **json**: Built-in JSON handling
- **orjson**: Faster JSON library (optional)
- **msgpack**: Binary serialization (optional)

## 6. Our Banking API Implementation

Let's examine how we've used Starlette concepts in our banking API project.

### 6.1 Application Structure

Our main application entry point is in `api/main.py`:

```python
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.responses import JSONResponse
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware

# Import our route definitions
from api.bank_api import bank_routes
from api.customer_api import customer_routes
from api.account_api import account_routes

# Create the Starlette application
app = Starlette(
    debug=True,
    routes=routes,
    middleware=middleware,
    exception_handlers=exception_handlers
)
```

### 6.2 Routing System

Starlette uses a powerful routing system that allows us to organize our API endpoints:

```python
# In api/main.py
routes = [
    Route("/", homepage),
    Mount("/banks", routes=bank_routes),
    Mount("/customers", routes=customer_routes),
    Mount("/accounts", routes=account_routes),
]
```

The `Mount` feature allows us to group related endpoints under a common prefix, making our API structure clean and organized.

### 6.3 HTTP Endpoints with HTTPEndpoint Class

We use Starlette's `HTTPEndpoint` class to create RESTful endpoints:

```python
# In api/bank_api.py
from starlette.endpoints import HTTPEndpoint

class BanksEndpoint(HTTPEndpoint):
    async def get(self, request):
        """Handle GET requests - list all banks"""
        banks = bank_service.list_banks()
        return JSONResponse([bank.to_dict() for bank in banks])
    
    async def post(self, request):
        """Handle POST requests - create a new bank"""
        try:
            data = await request.json()
            # Process the data and create a bank
            bank = bank_service.create_bank(
                name=data['name'],
                address=address,
                bic_code=data['bic_code']
            )
            return JSONResponse(bank.to_dict(), status_code=201)
        except Exception as e:
            return JSONResponse(
                {"error": f"Failed to create bank: {str(e)}"}, 
                status_code=400
            )
```

### 6.4 Middleware Implementation

We use middleware to add cross-cutting concerns like CORS (Cross-Origin Resource Sharing):

```python
middleware = [
    Middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
]
```

### 6.5 Exception Handling

Starlette allows us to define custom exception handlers:

```python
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

exception_handlers = {
    404: not_found,
    500: server_error
}
```

## 7. Advanced Concepts in Our Implementation

### 7.1 Service Layer Pattern

We've implemented a clean architecture with separate service layers:

```python
# In services/bank_service.py
class BankService:
    def __init__(self):
        self.banks: Dict[str, Bank] = {}
    
    def create_bank(self, name: str, address: Address, bic_code: str) -> Bank:
        bank = Bank(name, address, bic_code)
        self.banks[bank.id] = bank
        return bank
```

This separation allows us to:
- Keep business logic separate from HTTP concerns
- Make our code more testable
- Enable easier maintenance and updates

### 7.2 Dependency Injection

Our services are instantiated and shared across endpoints:

```python
# In api/bank_api.py
bank_service = BankService()
branch_service = BranchService(bank_service)
```

This creates singleton-like service instances that maintain state throughout the application lifecycle.

### 7.3 Async/Await Pattern

All our endpoint handlers are async functions:

```python
async def get(self, request):
    # Async operations can be performed here
    banks = bank_service.list_banks()
    return JSONResponse([bank.to_dict() for bank in banks])
```

This allows Starlette to handle many concurrent requests efficiently.

## 8. Performance and Scalability Considerations

### 8.1 Async Architecture Benefits

- **High Concurrency**: Handle thousands of simultaneous connections
- **Resource Efficiency**: Minimal memory overhead per connection
- **Non-blocking I/O**: Database calls and file operations don't block other requests

### 8.2 Memory Management

Our implementation uses:
- Efficient data structures (dictionaries for fast lookups)
- Proper object lifecycle management
- Minimal memory footprint per request

### 8.3 Error Handling

We've implemented comprehensive error handling:
- Validation at input boundaries
- Graceful degradation for unexpected errors
- Proper HTTP status codes for different error types

## 9. Best Practices Demonstrated

### 9.1 Separation of Concerns

- **Models**: Data structures and business logic
- **Services**: Business operations and data management
- **API**: HTTP interface and request/response handling
- **Tests**: Verification of functionality

### 9.2 RESTful Design

- Proper HTTP methods (GET, POST, PUT, DELETE)
- Meaningful URL structures
- Appropriate status codes
- Consistent response formats

### 9.3 Code Organization

- Modular structure with clear responsibilities
- Reusable components
- Consistent naming conventions
- Well-documented code

## 10. Running the Server

Our server is started with:

```bash
uvicorn api.main:app --host 127.0.0.1 --port 8006 --reload
```

Or through our custom script:

```python
# run_server.py
if __name__ == "__main__":
    uvicorn.run(
        "api.main:app",
        host="127.0.0.1",
        port=8006,
        reload=True,
        log_level="info"
    )
```

The `--reload` flag enables auto-reloading during development, automatically restarting the server when code changes are detected.

## 11. Advanced Starlette Features

### 11.1 Background Tasks

Starlette supports background task execution:

```python
from starlette.background import BackgroundTask

async def send_email(email):
    # Send email asynchronously
    pass

async def create_user(request):
    # Create user logic
    task = BackgroundTask(send_email, "user@example.com")
    return JSONResponse(
        {"message": "User created"},
        background=task
    )
```

### 11.2 WebSocket Support

Starlette provides built-in WebSocket support:

```python
from starlette.websockets import WebSocket

async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    while True:
        data = await websocket.receive_text()
        await websocket.send_text(f"Message text was: {data}")
    await websocket.close()
```

### 11.3 Streaming Responses

For large data or real-time updates:

```python
from starlette.responses import StreamingResponse

async def slow_numbers():
    for i in range(10):
        await asyncio.sleep(1)
        yield str(i)

async def stream_numbers(request):
    generator = slow_numbers()
    return StreamingResponse(generator, media_type="text/plain")
```

## 12. Integration with Other Python Ecosystem

### 12.1 Database Integration

Starlette works well with async database libraries:

```python
# Using async database drivers
import asyncpg
import databases

DATABASE_URL = "postgresql://user:password@localhost/dbname"
database = databases.Database(DATABASE_URL)

async def get_users(request):
    query = "SELECT * FROM users"
    results = await database.fetch_all(query)
    return JSONResponse(results)
```

### 12.2 Template Rendering

For server-side rendering:

```python
from starlette.templating import Jinja2Templates

templates = Jinja2Templates(directory="templates")

async def homepage(request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "title": "Banking API"}
    )
```

### 12.3 Authentication and Security

Integration with authentication libraries:

```python
from starlette.authentication import (
    AuthenticationBackend,
    AuthCredentials,
    BaseUser
)

class JWTAuthenticationBackend(AuthenticationBackend):
    async def authenticate(self, request):
        # JWT token validation logic
        pass
```

## Conclusion

Our banking API demonstrates a production-ready implementation of a modern web service using Starlette. It showcases:

1. **Proper server architecture** with clear separation of concerns
2. **Async programming patterns** for high performance
3. **RESTful API design** principles
4. **Error handling and middleware** for robustness
5. **Clean code organization** following best practices

Starlette's design leverages advanced Python features like asyncio, type hints, and decorators to provide a powerful yet simple framework for building web applications. Its modular architecture allows developers to use only the components they need while providing hooks for extension and customization.

This implementation serves as a solid foundation that can be extended with additional features like database persistence, authentication, and more complex business logic while maintaining its clean architecture and performance characteristics.