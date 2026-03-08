"""
File operation tools for MCP server.
Provides secure file reading, directory listing, error extraction, and comparison.
"""
import os
import re
from typing import List, Dict, Any, Tuple
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

# Security: Maximum file size to read (10MB)
MAX_FILE_SIZE = 10 * 1024 * 1024

# Error patterns to detect in logs
ERROR_PATTERNS = [
    r'ERROR',
    r'Exception',
    r'Traceback',
    r'FATAL',
    r'CRITICAL',
    r'Failed',
    r'Error:',
    r'Exception:',
]


class FileTools:
    """Secure file operation tools."""
    
    def __init__(self, base_path: str | None = None):
        """
        Initialize file tools with optional base path restriction.
        
        Args:
            base_path: Base directory to restrict operations to
        """
        self.base_path = Path(base_path) if base_path else None
    
    def _validate_path(self, path: str) -> Path:
        """
        Validate and resolve path to prevent directory traversal attacks.
        
        Args:
            path: Path to validate
            
        Returns:
            Resolved Path object
            
        Raises:
            ValueError: If path is invalid or outside base_path
        """
        try:
            resolved_path = Path(path).resolve()
            
            # Check if path exists
            if not resolved_path.exists():
                raise ValueError(f"Path does not exist: {path}")
            
            # If base_path is set, ensure resolved path is within it
            if self.base_path:
                try:
                    resolved_path.relative_to(self.base_path)
                except ValueError:
                    raise ValueError(f"Path outside allowed directory: {path}")
            
            return resolved_path
        except Exception as e:
            logger.error(f"Path validation failed for {path}: {e}")
            raise ValueError(f"Invalid path: {path}")
    
    def read_file(self, path: str) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Read file contents with size validation.
        
        Args:
            path: Path to file
            
        Returns:
            Tuple of (success, content/error_message, metadata)
        """
        try:
            file_path = self._validate_path(path)
            
            if not file_path.is_file():
                return False, f"Not a file: {path}", {}
            
            file_size = file_path.stat().st_size
            
            if file_size > MAX_FILE_SIZE:
                return False, f"File too large: {file_size} bytes (max: {MAX_FILE_SIZE})", {}
            
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            metadata = {
                'file_size': file_size,
                'line_count': content.count('\n') + 1
            }
            
            logger.info(f"Successfully read file: {path} ({file_size} bytes)")
            return True, content, metadata
            
        except Exception as e:
            logger.error(f"Error reading file {path}: {e}")
            return False, str(e), {}
    
    def list_directory(self, path: str, recursive: bool = False) -> Tuple[bool, Dict[str, List[str]], str]:
        """
        List directory contents.
        
        Args:
            path: Directory path
            recursive: Whether to list recursively
            
        Returns:
            Tuple of (success, {files, directories}, error_message)
        """
        try:
            dir_path = self._validate_path(path)
            
            if not dir_path.is_dir():
                return False, {}, f"Not a directory: {path}"
            
            files = []
            directories = []
            
            if recursive:
                for root, dirs, filenames in os.walk(dir_path):
                    for d in dirs:
                        directories.append(str(Path(root) / d))
                    for f in filenames:
                        files.append(str(Path(root) / f))
            else:
                for item in dir_path.iterdir():
                    if item.is_file():
                        files.append(str(item))
                    elif item.is_dir():
                        directories.append(str(item))
            
            logger.info(f"Listed directory: {path} ({len(files)} files, {len(directories)} dirs)")
            return True, {'files': files, 'directories': directories}, ""
            
        except Exception as e:
            logger.error(f"Error listing directory {path}: {e}")
            return False, {}, str(e)
    
    def extract_errors(self, path: str) -> Tuple[bool, List[Dict[str, Any]], str]:
        """
        Extract error lines from log file.
        
        Args:
            path: Path to log file
            
        Returns:
            Tuple of (success, error_list, error_message)
        """
        try:
            success, content, metadata = self.read_file(path)
            
            if not success:
                return False, [], content
            
            errors = []
            lines = content.split('\n')
            
            for line_num, line in enumerate(lines, 1):
                for pattern in ERROR_PATTERNS:
                    if re.search(pattern, line, re.IGNORECASE):
                        errors.append({
                            'line_number': line_num,
                            'content': line.strip(),
                            'pattern_matched': pattern
                        })
                        break
            
            logger.info(f"Extracted {len(errors)} errors from {path}")
            return True, errors, ""
            
        except Exception as e:
            logger.error(f"Error extracting errors from {path}: {e}")
            return False, [], str(e)
    
    def compare_files(self, file1: str, file2: str) -> Tuple[bool, List[str], float, str]:
        """
        Compare two files and return differences.
        
        Args:
            file1: Path to first file
            file2: Path to second file
            
        Returns:
            Tuple of (success, differences, similarity_score, error_message)
        """
        try:
            import difflib
            
            success1, content1, _ = self.read_file(file1)
            if not success1:
                return False, [], 0.0, f"Failed to read {file1}: {content1}"
            
            success2, content2, _ = self.read_file(file2)
            if not success2:
                return False, [], 0.0, f"Failed to read {file2}: {content2}"
            
            lines1 = content1.splitlines(keepends=True)
            lines2 = content2.splitlines(keepends=True)
            
            # Generate unified diff
            diff = list(difflib.unified_diff(
                lines1, lines2,
                fromfile=file1,
                tofile=file2,
                lineterm=''
            ))
            
            # Calculate similarity score
            similarity = difflib.SequenceMatcher(None, content1, content2).ratio()
            
            logger.info(f"Compared files: {file1} vs {file2} (similarity: {similarity:.2%})")
            return True, diff, similarity, ""
            
        except Exception as e:
            logger.error(f"Error comparing files: {e}")
            return False, [], 0.0, str(e)


