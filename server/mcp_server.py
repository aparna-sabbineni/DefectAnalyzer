"""
MCP Server implementation using FastAPI.
Provides REST endpoints for file operations and defect analysis.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import logging
from typing import Dict, Any

from .models import (
    FileReadRequest, FileReadResponse,
    DirectoryListRequest, DirectoryListResponse,
    ErrorExtractionRequest, ErrorExtractionResponse,
    FileComparisonRequest, FileComparisonResponse,
    DefectSearchRequest, DefectSearchResponse
)
from .file_tools import FileTools
from .defect_repository import DefectRepository

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="MCP Defect Analysis Server",
    description="Model Context Protocol server for defect and failure analysis",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize tools
file_tools = FileTools()
defect_repo = DefectRepository()


@app.get("/")
async def root() -> Dict[str, str]:
    """Root endpoint."""
    return {
        "message": "MCP Defect Analysis Server",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/api/read_file", response_model=FileReadResponse)
async def read_file(request: FileReadRequest) -> FileReadResponse:
    """
    Read file contents.
    
    Args:
        request: File read request
        
    Returns:
        File contents or error
    """
    try:
        logger.info(f"Reading file: {request.path}")
        success, content, metadata = file_tools.read_file(request.path)
        
        if success:
            return FileReadResponse(
                success=True,
                content=content,
                file_size=metadata.get('file_size')
            )
        else:
            return FileReadResponse(
                success=False,
                error=content
            )
    
    except Exception as e:
        logger.error(f"Error in read_file endpoint: {e}")
        return FileReadResponse(
            success=False,
            error=str(e)
        )


@app.post("/api/list_directory", response_model=DirectoryListResponse)
async def list_directory(request: DirectoryListRequest) -> DirectoryListResponse:
    """
    List directory contents.
    
    Args:
        request: Directory list request
        
    Returns:
        Directory contents or error
    """
    try:
        logger.info(f"Listing directory: {request.path} (recursive={request.recursive})")
        success, contents, error = file_tools.list_directory(request.path, request.recursive)
        
        if success:
            return DirectoryListResponse(
                success=True,
                files=contents.get('files', []),
                directories=contents.get('directories', [])
            )
        else:
            return DirectoryListResponse(
                success=False,
                error=error
            )
    
    except Exception as e:
        logger.error(f"Error in list_directory endpoint: {e}")
        return DirectoryListResponse(
            success=False,
            error=str(e)
        )


@app.post("/api/extract_errors", response_model=ErrorExtractionResponse)
async def extract_errors(request: ErrorExtractionRequest) -> ErrorExtractionResponse:
    """
    Extract errors from log file.
    
    Args:
        request: Error extraction request
        
    Returns:
        Extracted errors or error message
    """
    try:
        logger.info(f"Extracting errors from: {request.path}")
        success, errors, error_msg = file_tools.extract_errors(request.path)
        
        if success:
            return ErrorExtractionResponse(
                success=True,
                errors=errors
            )
        else:
            return ErrorExtractionResponse(
                success=False,
                error=error_msg
            )
    
    except Exception as e:
        logger.error(f"Error in extract_errors endpoint: {e}")
        return ErrorExtractionResponse(
            success=False,
            error=str(e)
        )


@app.post("/api/compare_files", response_model=FileComparisonResponse)
async def compare_files(request: FileComparisonRequest) -> FileComparisonResponse:
    """
    Compare two files.
    
    Args:
        request: File comparison request
        
    Returns:
        File differences and similarity score
    """
    try:
        logger.info(f"Comparing files: {request.file1} vs {request.file2}")
        success, differences, similarity, error = file_tools.compare_files(
            request.file1,
            request.file2
        )
        
        if success:
            return FileComparisonResponse(
                success=True,
                differences=differences,
                similarity_score=similarity
            )
        else:
            return FileComparisonResponse(
                success=False,
                error=error
            )
    
    except Exception as e:
        logger.error(f"Error in compare_files endpoint: {e}")
        return FileComparisonResponse(
            success=False,
            error=str(e)
        )


@app.post("/api/search_defects", response_model=DefectSearchResponse)
async def search_defects(request: DefectSearchRequest) -> DefectSearchResponse:
    """
    Search defect repository.
    
    Args:
        request: Defect search request
        
    Returns:
        Matching defects
    """
    try:
        logger.info(f"Searching defects with keywords: {request.keywords}")
        matches = defect_repo.search_defects(
            request.keywords,
            request.folder_path
        )
        
        return DefectSearchResponse(
            success=True,
            matches=matches
        )
    
    except Exception as e:
        logger.error(f"Error in search_defects endpoint: {e}")
        return DefectSearchResponse(
            success=False,
            error=str(e)
        )


@app.get("/api/list_defects")
async def list_defects() -> Dict[str, Any]:
    """
    List all defects in repository.
    
    Returns:
        List of defects
    """
    try:
        logger.info("Listing all defects")
        defects = defect_repo.list_all_defects()
        
        return {
            "success": True,
            "defects": defects,
            "count": len(defects)
        }
    
    except Exception as e:
        logger.error(f"Error in list_defects endpoint: {e}")
        return {
            "success": False,
            "error": str(e)
        }


@app.post("/api/save_defect")
async def save_defect(defect_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Save defect analysis to repository.
    
    Args:
        defect_data: Defect analysis data
        
    Returns:
        Defect ID
    """
    try:
        logger.info("Saving defect analysis")
        defect_id = defect_repo.save_defect(defect_data)
        
        return {
            "success": True,
            "defect_id": defect_id
        }
    
    except Exception as e:
        logger.error(f"Error in save_defect endpoint: {e}")
        return {
            "success": False,
            "error": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting MCP Server...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )


