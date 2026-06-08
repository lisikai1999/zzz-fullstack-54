from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base
from routers import products, boxes, pallets, packing, palletization

Base.metadata.create_all(bind=engine)

app = FastAPI(title="3D Bin Packing & Palletization System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router)
app.include_router(boxes.router)
app.include_router(pallets.router)
app.include_router(packing.router)
app.include_router(palletization.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
