from fastapi import FastAPI

app = FastAPI(
    title="RFX Trading Journal API",
    version="0.1.0",
    description="Local-first MT5 trading journal ingestion API.",
)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "rfx-trading-journal-api"}
