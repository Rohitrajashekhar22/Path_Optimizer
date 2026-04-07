from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from tools import RouteOptimizerTool
from llm import llm
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Path Optimization Agent", description="AI-powered route optimization")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Pydantic model for request
class RouteRequest(BaseModel):
    start: str
    end: str
    stops: list[str] = []

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main HTML page"""
    with open("static/index.html", "r") as f:
        return f.read()

@app.post("/optimize-route")
async def optimize_route(request: RouteRequest):
    """
    Optimize route endpoint
    Accepts start, end, and optional stops
    Returns optimized route information
    """
    try:
        logger.info(f"Received request: {request}")

        # Prepare locations list
        locations = [request.start] + request.stops + [request.end]

        # Use the RouteOptimizerTool to get the optimized route
        tool = RouteOptimizerTool()
        result = tool._run(', '.join(locations))

        # Use LLM to provide additional reasoning and explanation
        explanation_prompt = f"Based on the optimized route: {result}, provide a brief explanation of why this route is optimal and any additional travel tips for these locations: {', '.join(locations)}."
        explanation_response = llm.invoke(explanation_prompt)
        explanation = explanation_response.content

        # Combine tool result with LLM explanation
        response = f"{result}\n\n{explanation}"

        logger.info(f"Response: {response}")

        return {"result": response}

    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy"}