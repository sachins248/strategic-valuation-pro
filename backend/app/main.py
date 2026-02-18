from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .models import FinancialsInput, DCFAssumptions, ValuationResult, CompsInput, CompsResult
from .dcf import DCFEngine
from .comps import CompsEngine

app = FastAPI(
    title="Strategic Valuation Pro API",
    description="Backend calculation engine for Equity Valuation & Strategic Advisory",
    version="1.0.0"
)

# CORS Setup - Allow frontend to communicate
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, set to specific frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "System Operational", "message": "Valuation Engine Ready"}

class FullDCFRequest(DCFAssumptions):
    # Combine Financials and Assumptions for a single POST body convenience
    # But inheriting pydantic models can be tricky.
    # Let's compose them.
    pass

from pydantic import BaseModel

class ValuationRequest(BaseModel):
    financials: FinancialsInput
    assumptions: DCFAssumptions

@app.post("/api/dcf", response_model=ValuationResult)
def calculate_dcf(request: ValuationRequest):
    try:
        engine = DCFEngine(request.financials, request.assumptions)
        result = engine.calculate_dcf()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/comps", response_model=CompsResult)
def calculate_comps(request: CompsInput):
    try:
        engine = CompsEngine(request)
        result = engine.calculate_comps()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
