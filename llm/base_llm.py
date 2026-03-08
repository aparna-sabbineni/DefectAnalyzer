"""
Abstract base class for LLM providers.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class BaseLLM(ABC):
    """Abstract base class for LLM providers."""
    
    def __init__(self, model_name: str, **kwargs):
        """
        Initialize LLM provider.
        
        Args:
            model_name: Name of the model to use
            **kwargs: Additional provider-specific parameters
        """
        self.model_name = model_name
        self.config = kwargs
        logger.info(f"Initialized {self.__class__.__name__} with model: {model_name}")
    
    @abstractmethod
    async def generate_analysis(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        config_differences: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate defect analysis using LLM.
        
        Args:
            prompt: User prompt with defect information
            system_prompt: System prompt for context
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            config_differences: Configuration differences for fallback
            
        Returns:
            Dictionary containing analysis results
        """
        pass
    
    @abstractmethod
    def validate_response(self, response: str) -> tuple[bool, Optional[Dict[str, Any]]]:
        """
        Validate and parse LLM response.
        
        Args:
            response: Raw LLM response
            
        Returns:
            Tuple of (is_valid, parsed_data)
        """
        pass
    
    def _extract_json_from_response(self, response: str) -> Optional[Dict[str, Any]]:
        """
        Extract JSON from response text with improved parsing.
        
        Args:
            response: Response text that may contain JSON
            
        Returns:
            Parsed JSON dict or None
        """
        import json
        import re
        
        # Clean up response
        response = response.strip()
        
        # Check if response is too short or just a single character/incomplete
        if len(response) < 20:
            logger.warning(f"Response too short: '{response}'")
            return None
        
        # Check for incomplete JSON (just opening/closing braces)
        if response in ['{', '}', '[', ']', '{}', '[]']:
            logger.warning(f"Response is incomplete JSON: '{response}'")
            return None
        
        try:
            # Try direct JSON parse
            return json.loads(response)
        except json.JSONDecodeError as e:
            logger.debug(f"Direct JSON parse failed: {e}")
        
        # Try to find JSON in markdown code blocks
        json_pattern = r'```(?:json)?\s*(\{.*?\})\s*```'
        matches = re.findall(json_pattern, response, re.DOTALL)
        
        if matches:
            for match in matches:
                try:
                    return json.loads(match)
                except json.JSONDecodeError:
                    # Try to fix common JSON issues
                    fixed = self._fix_common_json_issues(match)
                    if fixed:
                        try:
                            return json.loads(fixed)
                        except json.JSONDecodeError:
                            continue
        
        # Try to find JSON object in text (improved pattern)
        # Look for outermost braces
        start_idx = response.find('{')
        if start_idx != -1:
            # Find matching closing brace
            brace_count = 0
            end_idx = -1
            for i in range(start_idx, len(response)):
                if response[i] == '{':
                    brace_count += 1
                elif response[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        end_idx = i
                        break
            
            if end_idx > start_idx:
                json_str = response[start_idx:end_idx+1]
                
                # Check if JSON string is substantial enough
                if len(json_str) < 20:
                    logger.warning(f"Extracted JSON too short: '{json_str}'")
                    return None
                
                try:
                    parsed = json.loads(json_str)
                    # Validate it has expected keys
                    if 'root_cause' in parsed or 'issue_category' in parsed:
                        return parsed
                except json.JSONDecodeError:
                    # Try to fix common issues
                    fixed = self._fix_common_json_issues(json_str)
                    if fixed:
                        try:
                            parsed = json.loads(fixed)
                            if 'root_cause' in parsed or 'issue_category' in parsed:
                                return parsed
                        except json.JSONDecodeError:
                            logger.debug("Failed to parse even after fixing common issues")
        
        logger.warning(f"Could not extract valid JSON from response (length: {len(response)})")
        return None
    
    def _fix_common_json_issues(self, json_str: str) -> Optional[str]:
        """
        Attempt to fix common JSON formatting issues.
        
        Args:
            json_str: Potentially malformed JSON string
            
        Returns:
            Fixed JSON string or None
        """
        import re
        
        try:
            # Remove any markdown code blocks
            json_str = re.sub(r'```json\s*', '', json_str)
            json_str = re.sub(r'```\s*', '', json_str)
            
            # Fix question marks used instead of colons - MOST CRITICAL FIX
            # Pattern 1: "key"? value -> "key": value
            json_str = re.sub(r'"([^"]+)"\s*\?\s*', r'"\1": ', json_str)
            
            # Pattern 2: Handle nested objects with question marks
            # "key"? { -> "key": {
            json_str = re.sub(r'"\s*\?\s*\{', '": {', json_str)
            
            # Pattern 3: Handle question marks before arrays
            # "key"? [ -> "key": [
            json_str = re.sub(r'"\s*\?\s*\[', '": [', json_str)
            
            # Fix unquoted keys (e.g., {key: "value"} -> {"key": "value"})
            # But be careful not to quote already quoted keys
            json_str = re.sub(r'([{,]\s*)(\w+)(\s*:\s*)', r'\1"\2"\3', json_str)
            
            # Fix single quotes to double quotes
            json_str = json_str.replace("'", '"')
            
            # Fix trailing commas before closing braces/brackets
            json_str = re.sub(r',(\s*[}\]])', r'\1', json_str)
            
            # Fix missing commas between properties (but not in strings)
            json_str = re.sub(r'"\s*\n\s*"', '",\n"', json_str)
            
            # Fix boolean values - ensure lowercase
            json_str = re.sub(r':\s*True\b', ': true', json_str)
            json_str = re.sub(r':\s*False\b', ': false', json_str)
            
            # Fix None to null
            json_str = re.sub(r':\s*None\b', ': null', json_str)
            
            return json_str
        except Exception as e:
            logger.debug(f"Error fixing JSON: {e}")
            return None
    
    def _validate_analysis_structure(self, data: Dict[str, Any]) -> bool:
        """
        Validate that analysis data has required fields.
        
        Args:
            data: Analysis data dictionary
            
        Returns:
            True if valid structure
        """
        required_fields = [
            'root_cause',
            'issue_category',
            'is_repeated_issue',
            'suggested_fixes',
            'risk_level',
            'confidence_score'
        ]
        
        for field in required_fields:
            if field not in data:
                logger.warning(f"Missing required field: {field}")
                return False
        
        return True
    
    def get_provider_name(self) -> str:
        """Get provider name."""
        return self.__class__.__name__.replace('Provider', '')


