from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
import httpx
import uvicorn
import os

app = FastAPI(title="Azure Computer Vision Tester")

# Create templates directory if it doesn't exist
os.makedirs("templates", exist_ok=True)
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def read_item(request: Request):
    return templates.TemplateResponse(request,"index.html", {"request": request, "result": None, "error": None})

@app.post("/", response_class=HTMLResponse)
async def test_api(
    request: Request,
    endpoint: str = Form(...),
    api_key: str = Form(...),
    image_url: str = Form(...)
):
    result = None
    error = None
    
    # Strip trailing slash from endpoint if present
    endpoint = endpoint.rstrip("/")
    
    # Azure Computer Vision API Analyze endpoint (using Vision v3.2 for simplicity)
    analyze_url = f"{endpoint}/vision/v3.2/analyze?visualFeatures=Categories,Description,Color"
    
    headers = {
        "Ocp-Apim-Subscription-Key": api_key,
        "Content-Type": "application/json"
    }
    
    data = {
        "url": image_url
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(analyze_url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPStatusError as e:
            error = f"HTTP Error: {e.response.status_code} - {e.response.text}"
        except Exception as e:
            error = f"Error: {str(e)}"

    return templates.TemplateResponse("index.html", {
        "request": request,
        "result": result,
        "error": error,
        "endpoint": endpoint,
        "image_url": image_url
    })

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
