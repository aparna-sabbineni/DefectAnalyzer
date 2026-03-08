"""
OpenAI LLM provider implementation.
"""
import json
import os
from typing import Dict, Any, Optional
import logging

from .base_llm import BaseLLM

logger = logging.getLogger(__name__)


class OpenAIProvider(BaseLLM):
    """OpenAI API LLM provider."""
    
    def __init__(
        self,
        model_name: str = "gpt-4",
        api_key: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize OpenAI provider.
        
        Args:
            model_name: OpenAI model name (default: gpt-4)
            api_key: OpenAI API key (reads from env if not provided)
            **kwargs: Additional parameters
        """
        super().__init__(model_name, **kwargs)
        
        # Get API key from parameter or environment
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        
        if not self.api_key:
            raise ValueError(
                "OpenAI API key not provided. Set OPENAI_API_KEY environment variable "
                "or pass api_key parameter."
            )
        
        # Import OpenAI client
        try:
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(api_key=self.api_key)
            logger.info(f"OpenAI provider initialized with model: {model_name}")
        except ImportError:
            raise ImportError(
                "OpenAI package not installed. Install with: pip install openai"
            )
    
    async def generate_analysis(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        config_differences: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate defect analysis using OpenAI.
        
        Args:
            prompt: User prompt with defect information
            system_prompt: System prompt for context
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Dictionary containing analysis results
        """
        try:
            # Prepare messages
            messages = []
            
            if system_prompt:
                messages.append({
                    "role": "system",
                    "content": system_prompt
                })
            
            messages.append({
                "role": "user",
                "content": prompt
            })
            
            logger.info(f"Sending request to OpenAI API with model: {self.model_name}")
            
            # Make API call
            response = await self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"}  # Request JSON response
            )
            
            response_text = response.choices[0].message.content or ""
            
            logger.info(f"Received response from OpenAI ({len(response_text)} chars)")
            
            # Validate and parse response
            is_valid, parsed_data = self.validate_response(response_text)
            
            if not is_valid:
                # Retry once with more explicit instructions
                logger.warning("First attempt failed, retrying with explicit JSON instructions")
                
                retry_messages = messages.copy()
                retry_messages.append({
                    "role": "assistant",
                    "content": response_text
                })
                retry_messages.append({
                    "role": "user",
                    "content": "Please provide the response as valid JSON with all required fields."
                })
                
                retry_response = await self.client.chat.completions.create(
                    model=self.model_name,
                    messages=retry_messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    response_format={"type": "json_object"}
                )
                
                retry_text = retry_response.choices[0].message.content or ""
                is_valid, parsed_data = self.validate_response(retry_text)
                
                if not is_valid:
                    logger.error("Failed to get valid JSON response after retry")
                    return self._get_fallback_response(response_text)
            
            return parsed_data  # type: ignore
        
        except Exception as e:
            logger.error(f"Error generating analysis with OpenAI: {e}")
            raise
    
    def validate_response(self, response: str) -> tuple[bool, Optional[Dict[str, Any]]]:
        """
        Validate and parse OpenAI response.
        
        Args:
            response: Raw OpenAI response
            
        Returns:
            Tuple of (is_valid, parsed_data)
        """
        try:
            # Extract JSON from response
            parsed_data = self._extract_json_from_response(response)
            
            if not parsed_data:
                logger.warning("Could not extract JSON from response")
                return False, None
            
            # Validate structure
            if not self._validate_analysis_structure(parsed_data):
                logger.warning("Response missing required fields")
                return False, None
            
            # Ensure proper types
            parsed_data = self._normalize_response(parsed_data)
            
            logger.info("Response validation successful")
            return True, parsed_data
        
        except Exception as e:
            logger.error(f"Error validating response: {e}")
            return False, None
    
    def _normalize_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize response data types.
        
        Args:
            data: Raw parsed data
            
        Returns:
            Normalized data
        """
        # Ensure lists
        if not isinstance(data.get('suggested_fixes'), list):
            data['suggested_fixes'] = [str(data.get('suggested_fixes', ''))]
        
        if not isinstance(data.get('preventive_actions'), list):
            data['preventive_actions'] = [str(data.get('preventive_actions', ''))]
        
        if not isinstance(data.get('historical_reference'), list):
            data['historical_reference'] = [str(data.get('historical_reference', ''))]
        
        # Ensure boolean
        is_repeated = data.get('is_repeated_issue', False)
        if isinstance(is_repeated, str):
            data['is_repeated_issue'] = is_repeated.lower() in ['true', 'yes', '1']
        else:
            data['is_repeated_issue'] = bool(is_repeated)
        
        # Ensure float for confidence score
        try:
            data['confidence_score'] = float(data.get('confidence_score', 0.5))
        except (ValueError, TypeError):
            data['confidence_score'] = 0.5
        
        # Ensure strings
        for field in ['root_cause', 'issue_category', 'differences_summary', 
                      'impact_assessment', 'risk_level']:
            if field not in data:
                data[field] = "N/A"
            else:
                data[field] = str(data[field])
        
        return data
    
    def _get_fallback_response(self, raw_response: str) -> Dict[str, Any]:
        """
        Generate fallback response when JSON parsing fails.
        
        Args:
            raw_response: Raw response text
            
        Returns:
            Fallback analysis dictionary
        """
        logger.warning("Using fallback response structure")
        
        return {
            "root_cause": raw_response[:500] if raw_response else "Unable to determine root cause",
            "issue_category": "Unknown",
            "is_repeated_issue": False,
            "historical_reference": [],
            "differences_summary": "Analysis incomplete - JSON parsing failed",
            "impact_assessment": "Unable to assess impact",
            "suggested_fixes": ["Review logs manually", "Check system configuration"],
            "preventive_actions": ["Improve error logging", "Add monitoring"],
            "risk_level": "Medium",
            "confidence_score": 0.3
        }


