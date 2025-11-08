"""Application entry point"""
import uvicorn
from api.main import app

if __name__ == "__main__":
    uvicorn.run(
        "banking_api_project.api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )