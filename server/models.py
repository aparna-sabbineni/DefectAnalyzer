"""
Data models for MCP server and defect analysis.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class FileReadRequest(BaseModel):
    """Request model for reading a file."""
    path: str = Field(..., description="Path to the file to read")


class FileReadResponse(BaseModel):
    """Response model for file read operation."""
    success: bool
    content: Optional[str] = None
    error: Optional[str] = None
    file_size: Optional[int] = None


class DirectoryListRequest(BaseModel):
    """Request model for listing directory contents."""
    path: str = Field(..., description="Path to the directory")
    recursive: bool = Field(default=False, description="List recursively")


class DirectoryListResponse(BaseModel):
    """Response model for directory listing."""
    success: bool
    files: Optional[List[str]] = None
    directories: Optional[List[str]] = None
    error: Optional[str] = None


class ErrorExtractionRequest(BaseModel):
    """Request model for extracting errors from logs."""
    path: str = Field(..., description="Path to the log file")


class ErrorExtractionResponse(BaseModel):
    """Response model for error extraction."""
    success: bool
    errors: Optional[List[Dict[str, Any]]] = None
    error: Optional[str] = None


class FileComparisonRequest(BaseModel):
    """Request model for comparing two files."""
    file1: str = Field(..., description="Path to first file")
    file2: str = Field(..., description="Path to second file")


class FileComparisonResponse(BaseModel):
    """Response model for file comparison."""
    success: bool
    differences: Optional[List[str]] = None
    similarity_score: Optional[float] = None
    error: Optional[str] = None


class DefectSearchRequest(BaseModel):
    """Request model for searching defect repository."""
    folder_path: str = Field(..., description="Path to defect repository")
    keywords: List[str] = Field(..., description="Keywords to search for")


class DefectSearchResponse(BaseModel):
    """Response model for defect search."""
    success: bool
    matches: Optional[List[Dict[str, Any]]] = None
    error: Optional[str] = None


class DefectAnalysisResult(BaseModel):
    """Model for defect analysis result."""
    root_cause: str
    issue_category: str
    is_repeated_issue: bool
    historical_reference: List[str]
    differences_summary: str
    impact_assessment: str
    suggested_fixes: List[str]
    preventive_actions: List[str]
    risk_level: str
    confidence_score: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AnalysisRequest(BaseModel):
    """Request model for defect analysis."""
    new_log_content: Optional[str] = None
    new_config_content: Optional[str] = None
    issue_description: Optional[str] = None
    previous_log_content: Optional[str] = None
    previous_config_content: Optional[str] = None
    previous_defect_details: Optional[str] = None
    historical_folder_path: Optional[str] = None
    llm_provider: str = Field(default="ollama", description="LLM provider to use")


