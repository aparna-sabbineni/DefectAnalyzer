"""
MCP Client for communicating with the MCP server.
"""
import httpx
from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)


class MCPClient:
    """Client for MCP server communication."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize MCP client.
        
        Args:
            base_url: Base URL of MCP server
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = httpx.Timeout(300.0, connect=10.0)  # 5 minutes for LLM operations
        logger.info(f"MCP Client initialized with base URL: {self.base_url}")
    
    async def health_check(self) -> bool:
        """
        Check if MCP server is healthy.
        
        Returns:
            True if server is healthy
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/health")
                return response.status_code == 200
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False
    
    async def read_file(self, path: str) -> Dict[str, Any]:
        """
        Read file contents via MCP server.
        
        Args:
            path: File path
            
        Returns:
            Response dictionary
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/read_file",
                    json={"path": path}
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            logger.error(f"Error reading file {path}: {e}")
            return {"success": False, "error": str(e)}
    
    async def list_directory(self, path: str, recursive: bool = False) -> Dict[str, Any]:
        """
        List directory contents via MCP server.
        
        Args:
            path: Directory path
            recursive: Whether to list recursively
            
        Returns:
            Response dictionary
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/list_directory",
                    json={"path": path, "recursive": recursive}
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            logger.error(f"Error listing directory {path}: {e}")
            return {"success": False, "error": str(e)}
    
    async def extract_errors(self, path: str) -> Dict[str, Any]:
        """
        Extract errors from log file via MCP server.
        
        Args:
            path: Log file path
            
        Returns:
            Response dictionary with errors
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/extract_errors",
                    json={"path": path}
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            logger.error(f"Error extracting errors from {path}: {e}")
            return {"success": False, "error": str(e)}
    
    async def compare_files(self, file1: str, file2: str) -> Dict[str, Any]:
        """
        Compare two files via MCP server.
        
        Args:
            file1: First file path
            file2: Second file path
            
        Returns:
            Response dictionary with differences
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/compare_files",
                    json={"file1": file1, "file2": file2}
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            logger.error(f"Error comparing files: {e}")
            return {"success": False, "error": str(e)}
    
    async def search_defects(
        self,
        keywords: List[str],
        folder_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Search defect repository via MCP server.
        
        Args:
            keywords: Keywords to search for
            folder_path: Optional folder path to search in
            
        Returns:
            Response dictionary with matches
        """
        try:
            payload: Dict[str, Any] = {"keywords": keywords}
            if folder_path:
                payload["folder_path"] = folder_path
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/search_defects",
                    json=payload
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            logger.error(f"Error searching defects: {e}")
            return {"success": False, "error": str(e)}
    
    async def list_defects(self) -> Dict[str, Any]:
        """
        List all defects in repository.
        
        Returns:
            Response dictionary with defects
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/api/list_defects")
                response.raise_for_status()
                return response.json()
        except Exception as e:
            logger.error(f"Error listing defects: {e}")
            return {"success": False, "error": str(e)}
    
    async def save_defect(self, defect_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Save defect analysis to repository.
        
        Args:
            defect_data: Defect analysis data
            
        Returns:
            Response dictionary with defect ID
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/save_defect",
                    json=defect_data
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            logger.error(f"Error saving defect: {e}")
            return {"success": False, "error": str(e)}


