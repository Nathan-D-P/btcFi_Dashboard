from fastapi import FastAPI
from database import get_all_pools
import uvicorn

app = FastAPI()

@app.get("/api/pools")
def read_pools():
    return get_all_pools()

if __name__ == "__main__":
    import os
    from database import init_db
    os.makedirs("data", exist_ok=True)
    init_db()
    uvicorn.run(app, host="0.0.0.0", port=8000)
