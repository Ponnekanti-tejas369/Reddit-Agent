#!/usr/bin/env python3

import os
import time
import json
from typing import Dict, Optional, List, Any
from pathlib import Path
from fastapi import FastAPI, HTTPException, BackgroundTasks, Request, Form
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field, validator
import uvicorn

# Initialize environment variables
from dotenv import load_dotenv
load_dotenv()

# Set CONFIG_DIR environment variable if not set
if not os.getenv('CONFIG_DIR'):
    os.environ['CONFIG_DIR'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config')

# Import project modules
from src.utils.config import get_config, get_config_value
from src.utils.logging import get_logger
from main import process_reddit_data, is_valid_reddit_url

# Initialize logger
logger = get_logger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Reddit User Persona Agent API",
    description="API for generating Reddit user personas",
    version="1.0.0"
)

# Create templates directory if it doesn't exist
templates_dir = Path(__file__).parent / "templates"
templates_dir.mkdir(exist_ok=True)

# Create static directory if it doesn't exist
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)

# Create a simple HTML template for the web interface
with open(templates_dir / "index.html", "w") as f:
    f.write("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reddit User Persona Agent</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body { padding-top: 2rem; }
        .loading { display: none; }
        .result-container { display: none; margin-top: 2rem; }
        .error-message { color: red; display: none; }
    </style>
</head>
<body>
    <div class="container">
        <h1 class="mb-4">Reddit User Persona Agent</h1>
        <div class="card mb-4">
            <div class="card-body">
                <h5 class="card-title">Generate a Reddit User Persona</h5>
                <form id="persona-form">
                    <div class="mb-3">
                        <label for="reddit-url" class="form-label">Reddit URL</label>
                        <input type="text" class="form-control" id="reddit-url" name="reddit_url" 
                               placeholder="https://www.reddit.com/user/username" required>
                        <div class="form-text">Enter a Reddit user profile, subreddit, or post URL</div>
                    </div>
                    <div class="mb-3">
                        <label for="output-format" class="form-label">Output Format</label>
                        <select class="form-select" id="output-format" name="output_format">
                            <option value="markdown" selected>Markdown</option>
                            <option value="json">JSON</option>
                        </select>
                    </div>
                    <button type="submit" class="btn btn-primary">Generate Persona</button>
                </form>
            </div>
        </div>
        
        <div class="loading">
            <div class="d-flex align-items-center">
                <strong>Generating persona...</strong>
                <div class="spinner-border ms-auto" role="status" aria-hidden="true"></div>
            </div>
            <p class="mt-2">This may take a few minutes depending on the amount of Reddit data.</p>
        </div>
        
        <div class="error-message alert alert-danger"></div>
        
        <div class="result-container">
            <div class="card">
                <div class="card-header d-flex justify-content-between align-items-center">
                    <h5 class="mb-0">Persona Results</h5>
                    <div>
                        <button id="download-btn" class="btn btn-sm btn-success">Download</button>
                    </div>
                </div>
                <div class="card-body">
                    <div id="result-content"></div>
                </div>
            </div>
        </div>
    </div>
    
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
    <script>
        document.addEventListener('DOMContentLoaded', function() {
            const form = document.getElementById('persona-form');
            const loadingDiv = document.querySelector('.loading');
            const resultContainer = document.querySelector('.result-container');
            const resultContent = document.getElementById('result-content');
            const errorMessage = document.querySelector('.error-message');
            const downloadBtn = document.getElementById('download-btn');
            
            let currentResult = null;
            let currentFormat = 'markdown';
            
            form.addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const redditUrl = document.getElementById('reddit-url').value;
                const outputFormat = document.getElementById('output-format').value;
                currentFormat = outputFormat;
                
                // Show loading, hide results and errors
                loadingDiv.style.display = 'block';
                resultContainer.style.display = 'none';
                errorMessage.style.display = 'none';
                
                try {
                    const response = await fetch('/api/generate', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            reddit_url: redditUrl,
                            output_format: outputFormat
                        })
                    });
                    
                    const data = await response.json();
                    
                    if (!response.ok) {
                        throw new Error(data.detail || 'An error occurred');
                    }
                    
                    currentResult = data;
                    
                    // Display the result
                    if (outputFormat === 'markdown') {
                        resultContent.innerHTML = marked.parse(data.output);
                    } else {
                        resultContent.innerHTML = `<pre>${JSON.stringify(data.persona, null, 2)}</pre>`;
                    }
                    
                    // Show results, hide loading
                    resultContainer.style.display = 'block';
                    loadingDiv.style.display = 'none';
                    
                } catch (error) {
                    console.error('Error:', error);
                    errorMessage.textContent = error.message;
                    errorMessage.style.display = 'block';
                    loadingDiv.style.display = 'none';
                }
            });
            
            downloadBtn.addEventListener('click', function() {
                if (!currentResult) return;
                
                // Create dropdown menu for download options
                const dropdown = document.createElement('div');
                dropdown.className = 'dropdown-menu show';
                dropdown.style.position = 'absolute';
                dropdown.style.transform = 'translate3d(0px, 40px, 0px)';
                dropdown.style.top = '0px';
                dropdown.style.left = '0px';
                dropdown.style.willChange = 'transform';
                
                // Add options
                const formats = [
                    { name: 'Text File (.txt)', format: 'text' },
                    { name: currentFormat === 'markdown' ? 'Markdown (.md)' : 'JSON (.json)', format: currentFormat }
                ];
                
                formats.forEach(format => {
                    const option = document.createElement('a');
                    option.className = 'dropdown-item';
                    option.href = '#';
                    option.textContent = format.name;
                    option.addEventListener('click', function(e) {
                        e.preventDefault();
                        downloadFile(format.format);
                        document.body.removeChild(dropdown);
                    });
                    dropdown.appendChild(option);
                });
                
                // Position and show dropdown
                document.body.appendChild(dropdown);
                
                // Close dropdown when clicking outside
                document.addEventListener('click', function closeDropdown(e) {
                    if (!dropdown.contains(e.target) && e.target !== downloadBtn) {
                        if (document.body.contains(dropdown)) {
                            document.body.removeChild(dropdown);
                        }
                        document.removeEventListener('click', closeDropdown);
                    }
                });
                
                // Function to download file
                function downloadFile(format) {
                    const username = currentResult.persona.username || 'reddit_user';
                    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
                    
                    if (format === 'text' && currentResult.text_file_url) {
                        // Use the server-generated text file
                        window.location.href = currentResult.text_file_url;
                    } else {
                        // Generate file client-side
                        const extension = format === 'markdown' ? 'md' : (format === 'json' ? 'json' : 'txt');
                        const filename = `persona_${username}_${timestamp}.${extension}`;
                        
                        let content;
                        if (format === 'markdown' || format === 'text') {
                            content = currentResult.output;
                        } else if (format === 'json') {
                            content = JSON.stringify(currentResult.persona, null, 2);
                        }
                        
                        const blob = new Blob([content], { type: 'text/plain' });
                        const url = URL.createObjectURL(blob);
                        
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = filename;
                        document.body.appendChild(a);
                        a.click();
                        document.body.removeChild(a);
                        URL.revokeObjectURL(url);
                    }
                }
            });
        });
    </script>
</body>
</html>
    """)

# Create a simple CSS file for the web interface
with open(static_dir / "style.css", "w") as f:
    f.write("""
/* Add your custom styles here */
body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    line-height: 1.6;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
}

.card {
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    border: none;
    margin-bottom: 20px;
}

.card-header {
    background-color: #f8f9fa;
    border-bottom: 1px solid #e9ecef;
}

.btn-primary {
    background-color: #4a76a8;
    border-color: #4a76a8;
}

.btn-primary:hover {
    background-color: #3d6293;
    border-color: #3d6293;
}

.btn-success {
    background-color: #28a745;
    border-color: #28a745;
}

.btn-success:hover {
    background-color: #218838;
    border-color: #1e7e34;
}
    """)

# Mount static files
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Setup templates
templates = Jinja2Templates(directory=templates_dir)

# Define request models
class PersonaRequest(BaseModel):
    reddit_url: str = Field(..., description="Reddit URL (user profile, subreddit, or post)")
    output_format: str = Field("markdown", description="Output format (markdown or json)")
    
    @validator('reddit_url')
    def validate_reddit_url(cls, v):
        if not is_valid_reddit_url(v):
            raise ValueError(f"Invalid Reddit URL: {v}")
        return v
    
    @validator('output_format')
    def validate_output_format(cls, v):
        if v not in ["markdown", "json"]:
            raise ValueError(f"Invalid output format: {v}. Must be 'markdown' or 'json'.")
        return v

# Define response models
class PersonaResponse(BaseModel):
    success: bool = True
    persona: Dict[str, Any]
    output: str
    file_path: str
    text_file_path: Optional[str] = None
    text_file_url: Optional[str] = None

class ErrorResponse(BaseModel):
    detail: str

# Define background task for processing
def process_reddit_data_task(reddit_url: str, output_format: str) -> Dict:
    # Override output format for this request
    config = get_config()
    if 'output' not in config:
        config['output'] = {}
    config['output']['format'] = output_format
    
    # Process the Reddit data
    result = process_reddit_data(reddit_url)
    
    # Ensure text_file_path is included in the response if available
    if isinstance(result, dict) and "text_file_path" not in result and "file_path" in result:
        # Check if there's a corresponding text file
        text_file_path = result["file_path"].replace(".md", ".txt").replace(".json", ".txt")
        if os.path.exists(text_file_path):
            result["text_file_path"] = text_file_path
    
    return result

# Define routes
@app.get("/", response_class=HTMLResponse)
async def get_index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/generate", response_model=PersonaResponse, responses={400: {"model": ErrorResponse}})
async def generate_persona(request: PersonaRequest):
    try:
        # Process the Reddit data
        result = process_reddit_data_task(request.reddit_url, request.output_format)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        # Add text file URL to the response
        if "text_file_path" in result:
            text_filename = os.path.basename(result["text_file_path"])
            result["text_file_url"] = f"/api/download/{text_filename}"
        
        return result
    except Exception as e:
        logger.error(f"API persona generation failed: {e}", exc_info=True)
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/download/{file_path:path}")
async def download_file(file_path: str):
    save_path = get_config_value('output.save_path', './data/personas/')
    full_path = os.path.join(save_path, file_path)
    
    if not os.path.exists(full_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(full_path)

# Main entry point
if __name__ == "__main__":
    host = os.getenv("FASTAPI_HOST", "0.0.0.0")
    port = int(os.getenv("FASTAPI_PORT", "8000"))
    
    uvicorn.run("api:app", host=host, port=port, reload=True)