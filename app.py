from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from main import run_pipeline

app = FastAPI(title="Video Dialogue Search API")

# Allow CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure required directories exist
os.makedirs("temp", exist_ok=True)
os.makedirs("static", exist_ok=True)

class SearchRequest(BaseModel):
    url: str
    phrase: str

@app.post("/api/search")
def search_video(request: SearchRequest):
    print(f"API Request Received: URL={request.url} | Phrase={request.phrase}")
    try:
        result = run_pipeline(request.url, request.phrase)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
            
        # Extract just the filename from the absolute path and map it to our /temp route
        if "image_path" in result:
            filename = os.path.basename(result["image_path"])
            result["image_url"] = f"/temp/{filename}"
            
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Mount directories to serve extracted images and the frontend UI
app.mount("/temp", StaticFiles(directory="temp"), name="temp")
app.mount("/", StaticFiles(directory="static", html=True), name="static")
