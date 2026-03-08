"""
Diff engine for comparing files and configurations.
"""
import difflib
from typing import List, Tuple, Dict, Any
import logging

logger = logging.getLogger(__name__)


class DiffEngine:
    """Engine for comparing and analyzing differences."""
    
    @staticmethod
    def compare_text(
        text1: str,
        text2: str,
        context_lines: int = 3
    ) -> Tuple[List[str], float]:
        """
        Compare two text strings and return differences.
        
        Args:
            text1: First text
            text2: Second text
            context_lines: Number of context lines in diff
            
        Returns:
            Tuple of (diff_lines, similarity_score)
        """
        lines1 = text1.splitlines(keepends=True)
        lines2 = text2.splitlines(keepends=True)
        
        # Generate unified diff
        diff = list(difflib.unified_diff(
            lines1,
            lines2,
            fromfile='previous',
            tofile='current',
            lineterm='',
            n=context_lines
        ))
        
        # Calculate similarity
        similarity = difflib.SequenceMatcher(None, text1, text2).ratio()
        
        return diff, similarity
    
    @staticmethod
    def compare_files(
        file1_content: str,
        file2_content: str,
        file1_name: str = "file1",
        file2_name: str = "file2"
    ) -> Dict[str, Any]:
        """
        Compare two file contents and return detailed analysis.
        
        Args:
            file1_content: First file content
            file2_content: Second file content
            file1_name: Name of first file
            file2_name: Name of second file
            
        Returns:
            Dictionary with comparison results
        """
        lines1 = file1_content.splitlines(keepends=True)
        lines2 = file2_content.splitlines(keepends=True)
        
        # Generate diff
        diff = list(difflib.unified_diff(
            lines1,
            lines2,
            fromfile=file1_name,
            tofile=file2_name,
            lineterm=''
        ))
        
        # Calculate similarity
        similarity = difflib.SequenceMatcher(None, file1_content, file2_content).ratio()
        
        # Count changes
        additions = sum(1 for line in diff if line.startswith('+') and not line.startswith('+++'))
        deletions = sum(1 for line in diff if line.startswith('-') and not line.startswith('---'))
        
        return {
            'diff': diff,
            'similarity_score': similarity,
            'additions': additions,
            'deletions': deletions,
            'total_changes': additions + deletions,
            'is_identical': similarity == 1.0
        }
    
    @staticmethod
    def find_first_difference(text1: str, text2: str) -> Dict[str, Any]:
        """
        Find the first difference between two texts.
        
        Args:
            text1: First text
            text2: Second text
            
        Returns:
            Dictionary with first difference details
        """
        lines1 = text1.splitlines()
        lines2 = text2.splitlines()
        
        for i, (line1, line2) in enumerate(zip(lines1, lines2), 1):
            if line1 != line2:
                return {
                    'line_number': i,
                    'previous_line': line1,
                    'current_line': line2,
                    'found': True
                }
        
        # Check if one file is longer
        if len(lines1) != len(lines2):
            return {
                'line_number': min(len(lines1), len(lines2)) + 1,
                'previous_line': lines1[min(len(lines1), len(lines2))] if len(lines1) > len(lines2) else '',
                'current_line': lines2[min(len(lines1), len(lines2))] if len(lines2) > len(lines1) else '',
                'found': True,
                'note': 'Files have different lengths'
            }
        
        return {'found': False}
    
    @staticmethod
    def get_change_summary(diff_lines: List[str]) -> str:
        """
        Generate human-readable summary of changes.
        
        Args:
            diff_lines: Diff output lines
            
        Returns:
            Summary string
        """
        if not diff_lines:
            return "No changes detected"
        
        additions = sum(1 for line in diff_lines if line.startswith('+') and not line.startswith('+++'))
        deletions = sum(1 for line in diff_lines if line.startswith('-') and not line.startswith('---'))
        
        summary_parts = []
        
        if additions > 0:
            summary_parts.append(f"{additions} line(s) added")
        
        if deletions > 0:
            summary_parts.append(f"{deletions} line(s) deleted")
        
        if not summary_parts:
            return "Files are identical"
        
        return ", ".join(summary_parts)
    
    @staticmethod
    def highlight_critical_changes(
        diff_lines: List[str],
        critical_keywords: List[str] | None = None
    ) -> List[Dict[str, Any]]:
        """
        Identify critical changes based on keywords.
        
        Args:
            diff_lines: Diff output lines
            critical_keywords: Keywords that indicate critical changes
            
        Returns:
            List of critical changes
        """
        if critical_keywords is None:
            critical_keywords = [
                'password', 'secret', 'key', 'token', 'credential',
                'host', 'port', 'url', 'endpoint', 'database',
                'timeout', 'retry', 'limit', 'max', 'min'
            ]
        
        critical_changes = []
        
        for line in diff_lines:
            if line.startswith(('+', '-')) and not line.startswith(('+++', '---')):
                line_lower = line.lower()
                
                for keyword in critical_keywords:
                    if keyword in line_lower:
                        critical_changes.append({
                            'line': line,
                            'keyword': keyword,
                            'type': 'addition' if line.startswith('+') else 'deletion'
                        })
                        break
        
        return critical_changes


