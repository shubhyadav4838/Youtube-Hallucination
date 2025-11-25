import os
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dotenv import load_dotenv

# Import core logic
from src.ingestion import get_transcript, chunk_transcript
from src.processing import extract_claims, generate_search_query
from src.verification import verify_claim, judge_claim

load_dotenv()

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

class AnalyzeRequest(BaseModel):
    url: str

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/analyze")
async def analyze_video(request: AnalyzeRequest):
    url = request.url
    print(f"Analyzing URL: {url}")
    
    try:
        # 1. Ingestion
        transcript = get_transcript(url)
        if not transcript:
            raise HTTPException(status_code=400, detail="Could not fetch transcript. Please check the URL or try a different video.")
        
        # Chunking (Limit to first 3 chunks for demo speed/cost)
        chunks = chunk_transcript(transcript, chunk_size=5)
        if not chunks:
             raise HTTPException(status_code=400, detail="Transcript is empty.")
             
        processed_chunks = chunks[:3] 
        
        results = []
        
        for chunk in processed_chunks:
            # 2. Extraction
            claims = extract_claims(chunk['text'])
            
            for item in claims:
                claim_text = item.get('claim')
                if claim_text:
                    # 3. Verification
                    query = generate_search_query(claim_text)
                    evidence = verify_claim(query)
                    
                    # 4. Judgment
                    judgment = judge_claim(claim_text, evidence)
                    
                    results.append({
                        "timestamp": item.get('timestamp', chunk['start']),
                        "claim": claim_text,
                        "status": judgment.get('status'),
                        "reasoning": judgment.get('reasoning'),
                        "correction": judgment.get('correction'),
                        "source": judgment.get('source')
                    })
        
        return JSONResponse(content={"results": results})

    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
