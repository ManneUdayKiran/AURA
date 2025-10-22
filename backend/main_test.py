from fastapi import FastAPI

# Simple FastAPI app for testing
app = FastAPI(title="AURA Backend Test", version="1.0.0")

@app.get("/")
async def root():
    return {"message": "AURA Backend is running!"}

@app.get("/health")
async def health():
    return {"status": "healthy", "message": "AURA Backend API is operational"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)