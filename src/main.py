from fastapi import FastAPI

app = FastAPI(title="Revenda de Veículos", version="1.0.0")


@app.get("/health", tags=["Infra"])
def health():
    return {"status": "ok"}
