from fastapi import FastAPI

app = FastAPI(title="YouExpress API", version="0.1.0")


@app.get("/health", tags=["Health"])
def health() -> dict[str, str]:
    return {"status": "ok"}