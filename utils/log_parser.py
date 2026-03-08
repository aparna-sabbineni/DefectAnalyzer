"""
Log parser utilities for extracting and analyzing log data.
"""
import re
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class LogParser:
    """Parser for log files and error extraction."""
    
    # Common log patterns
    ERROR_PATTERNS = [
        r'ERROR',
        r'Exception',
        r'Traceback',
        r'FATAL',
        r'CRITICAL',
        r'Failed',
        r'Error:',
        r'Exception:',
        r'at \w+\.\w+',  # Stack trace
    ]
    
    TIMESTAMP_PATTERNS = [
        r'\d{4}-\d{2}-\d{2}[\sT]\d{2}:\d{2}:\d{2}',  # ISO format
        r'\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}:\d{2}',    # US format
        r'\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}',      # Syslog format
    ]
    
    @staticmethod
    def extract_errors(
        log_content: str,
        max_errors: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Extract error entries from log content.
        
        Args:
            log_content: Log file content
            max_errors: Maximum number of errors to extract
            
        Returns:
            List of error dictionaries
        """
        errors = []
        lines = log_content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            if len(errors) >= max_errors:
                break
            
            # Check if line contains error pattern
            for pattern in LogParser.ERROR_PATTERNS:
                if re.search(pattern, line, re.IGNORECASE):
                    error_entry = {
                        'line_number': line_num,
                        'content': line.strip(),
                        'pattern_matched': pattern,
                        'timestamp': LogParser._extract_timestamp(line),
                        'severity': LogParser._determine_severity(line)
                    }
                    errors.append(error_entry)
                    break
        
        logger.info(f"Extracted {len(errors)} errors from log")
        return errors
    
    @staticmethod
    def _extract_timestamp(line: str) -> Optional[str]:
        """
        Extract timestamp from log line.
        
        Args:
            line: Log line
            
        Returns:
            Timestamp string or None
        """
        for pattern in LogParser.TIMESTAMP_PATTERNS:
            match = re.search(pattern, line)
            if match:
                return match.group(0)
        return None
    
    @staticmethod
    def _determine_severity(line: str) -> str:
        """
        Determine severity level from log line.
        
        Args:
            line: Log line
            
        Returns:
            Severity level
        """
        line_upper = line.upper()
        
        if any(word in line_upper for word in ['FATAL', 'CRITICAL']):
            return 'CRITICAL'
        elif 'ERROR' in line_upper:
            return 'ERROR'
        elif 'WARN' in line_upper:
            return 'WARNING'
        elif 'INFO' in line_upper:
            return 'INFO'
        else:
            return 'UNKNOWN'
    
    @staticmethod
    def find_first_error(log_content: str) -> Optional[Dict[str, Any]]:
        """
        Find the first error in log content.
        
        Args:
            log_content: Log file content
            
        Returns:
            First error dictionary or None
        """
        errors = LogParser.extract_errors(log_content, max_errors=1)
        return errors[0] if errors else None
    
    @staticmethod
    def extract_stack_traces(log_content: str) -> List[Dict[str, Any]]:
        """
        Extract stack traces from log content.
        
        Args:
            log_content: Log file content
            
        Returns:
            List of stack trace dictionaries
        """
        stack_traces = []
        lines = log_content.split('\n')
        
        in_stack_trace = False
        current_trace = []
        trace_start_line = 0
        
        for line_num, line in enumerate(lines, 1):
            # Check for stack trace start
            if re.search(r'Traceback|Exception|Error:', line, re.IGNORECASE):
                if current_trace:
                    # Save previous trace
                    stack_traces.append({
                        'start_line': trace_start_line,
                        'end_line': line_num - 1,
                        'content': '\n'.join(current_trace)
                    })
                
                in_stack_trace = True
                current_trace = [line.strip()]
                trace_start_line = line_num
            
            elif in_stack_trace:
                # Continue collecting stack trace lines
                if line.strip().startswith(('at ', 'File ', '  ', '\t')) or re.search(r'^\s+\w+', line):
                    current_trace.append(line.strip())
                else:
                    # End of stack trace
                    if current_trace:
                        stack_traces.append({
                            'start_line': trace_start_line,
                            'end_line': line_num - 1,
                            'content': '\n'.join(current_trace)
                        })
                    in_stack_trace = False
                    current_trace = []
        
        # Add last trace if exists
        if current_trace:
            stack_traces.append({
                'start_line': trace_start_line,
                'end_line': len(lines),
                'content': '\n'.join(current_trace)
            })
        
        logger.info(f"Extracted {len(stack_traces)} stack traces")
        return stack_traces
    
    @staticmethod
    def group_errors_by_type(errors: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Group errors by exception type or pattern.
        
        Args:
            errors: List of error dictionaries
            
        Returns:
            Dictionary of grouped errors
        """
        grouped = {}
        
        for error in errors:
            content = error.get('content', '')
            
            # Try to extract exception type
            exception_match = re.search(r'(\w+Exception|\w+Error)', content)
            
            if exception_match:
                error_type = exception_match.group(1)
            else:
                error_type = error.get('pattern_matched', 'Unknown')
            
            if error_type not in grouped:
                grouped[error_type] = []
            
            grouped[error_type].append(error)
        
        return grouped
    
    @staticmethod
    def get_error_summary(errors: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate summary statistics for errors.
        
        Args:
            errors: List of error dictionaries
            
        Returns:
            Summary dictionary
        """
        if not errors:
            return {
                'total_errors': 0,
                'by_severity': {},
                'by_type': {},
                'first_error': None,
                'last_error': None
            }
        
        # Count by severity
        severity_counts = {}
        for error in errors:
            severity = error.get('severity', 'UNKNOWN')
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Group by type
        grouped = LogParser.group_errors_by_type(errors)
        type_counts = {k: len(v) for k, v in grouped.items()}
        
        return {
            'total_errors': len(errors),
            'by_severity': severity_counts,
            'by_type': type_counts,
            'first_error': errors[0] if errors else None,
            'last_error': errors[-1] if errors else None,
            'unique_types': len(grouped)
        }


