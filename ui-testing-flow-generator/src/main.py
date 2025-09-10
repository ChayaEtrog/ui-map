import sys
import os
# Add the src directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="UI Testing Flow Generator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routes after setting up the path
try:
    from api.routes.graph import router as graph_router
    app.include_router(graph_router, prefix="/api/v1")
except ImportError as e:
    print(f"Warning: Could not import graph router: {e}")
    graph_router = None

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ui-testing-flow-generator"}

@app.get("/")
def read_root():
    return {"message": "Welcome to the UI Testing Flow Generator API"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)