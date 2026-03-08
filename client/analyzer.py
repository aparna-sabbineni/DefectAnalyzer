"""
Defect analyzer that orchestrates MCP client and LLM providers.
"""
import logging
from typing import Dict, Any, Optional, List
from pathlib import Path

from client.mcp_client import MCPClient
from llm.base_llm import BaseLLM
from llm.ollama_provider import OllamaProvider
from llm.openai_provider import OpenAIProvider
from prompts.root_cause_prompt import build_analysis_prompt, SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class DefectAnalyzer:
    """Orchestrates defect analysis using MCP and LLM."""
    
    def __init__(
        self,
        mcp_base_url: str = "http://localhost:8000",
        llm_provider: str = "ollama",
        llm_model: str = "llama2:latest",
        openai_api_key: Optional[str] = None
    ):
        """
        Initialize defect analyzer.
        
        Args:
            mcp_base_url: MCP server base URL
            llm_provider: LLM provider ("ollama" or "openai")
            llm_model: Model name (default: llama2:latest for Ollama)
            openai_api_key: OpenAI API key (if using OpenAI)
        """
        self.mcp_client = MCPClient(base_url=mcp_base_url)
        self.llm_provider_name = llm_provider.lower()
        
        # Initialize LLM provider
        if self.llm_provider_name == "openai":
            self.llm: BaseLLM = OpenAIProvider(
                model_name=llm_model,
                api_key=openai_api_key
            )
        else:
            self.llm = OllamaProvider(model_name=llm_model)
        
        logger.info(f"Defect analyzer initialized with {self.llm_provider_name} provider")
    
    async def analyze_defect(
        self,
        new_log_content: Optional[str] = None,
        new_config_content: Optional[str] = None,
        issue_description: Optional[str] = None,
        previous_log_content: Optional[str] = None,
        previous_config_content: Optional[str] = None,
        previous_defect_details: Optional[str] = None,
        historical_folder_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Perform comprehensive defect analysis.
        
        Args:
            new_log_content: New log file content
            new_config_content: New config file content
            issue_description: User description of the issue
            previous_log_content: Previous log file content
            previous_config_content: Previous config file content
            previous_defect_details: Previous defect details
            historical_folder_path: Path to historical defects
            
        Returns:
            Analysis results dictionary
        """
        try:
            logger.info("Starting defect analysis")
            
            # Extract errors from new logs
            new_errors = []
            if new_log_content:
                new_errors = self._extract_errors_from_content(new_log_content)
                logger.info(f"Extracted {len(new_errors)} errors from new logs")
            
            # Extract errors from previous logs
            previous_errors = []
            if previous_log_content:
                previous_errors = self._extract_errors_from_content(previous_log_content)
                logger.info(f"Extracted {len(previous_errors)} errors from previous logs")
            
            # Compare configs if both provided
            config_differences = None
            if new_config_content and previous_config_content:
                config_differences = self._compare_configs(
                    new_config_content,
                    previous_config_content
                )
                logger.info("Compared configuration files")
            
            # Search historical defects if keywords available
            historical_matches = []
            if historical_folder_path and (new_errors or issue_description):
                keywords = self._extract_keywords(new_errors, issue_description)
                historical_matches = await self._search_historical_defects(
                    keywords,
                    historical_folder_path
                )
                logger.info(f"Found {len(historical_matches)} historical matches")
            
            # Build prompt for LLM
            prompt = build_analysis_prompt(
                new_errors=new_errors,
                new_config=new_config_content,
                issue_description=issue_description,
                previous_errors=previous_errors,
                previous_config=previous_config_content,
                previous_defect_details=previous_defect_details,
                config_differences=config_differences,
                historical_matches=historical_matches
            )
            
            logger.info("Generating analysis with LLM")
            
            # Generate analysis using LLM
            analysis_result = await self.llm.generate_analysis(
                prompt=prompt,
                system_prompt=SYSTEM_PROMPT,
                temperature=0.7,
                max_tokens=2000,
                config_differences=config_differences
            )
            
            # Add metadata
            analysis_result['provider'] = self.llm_provider_name
            analysis_result['model'] = self.llm.model_name
            
            logger.info("Analysis completed successfully")
            
            # Save to repository
            save_result = await self.mcp_client.save_defect(analysis_result)
            if save_result.get('success'):
                analysis_result['defect_id'] = save_result.get('defect_id')
                logger.info(f"Saved defect: {analysis_result['defect_id']}")
            
            return analysis_result
        
        except Exception as e:
            logger.error(f"Error during defect analysis: {e}")
            raise
    
    def _extract_errors_from_content(self, content: str) -> List[str]:
        """
        Extract error lines from content.
        
        Args:
            content: Log content
            
        Returns:
            List of error lines
        """
        import re
        
        error_patterns = [
            r'ERROR',
            r'Exception',
            r'Traceback',
            r'FATAL',
            r'CRITICAL',
            r'Failed',
        ]
        
        errors = []
        lines = content.split('\n')
        
        for line in lines:
            for pattern in error_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    errors.append(line.strip())
                    break
        
        return errors[:50]  # Limit to first 50 errors
    
    def _compare_configs(self, config1: str, config2: str) -> str:
        """
        Compare two configuration contents.
        
        Args:
            config1: First config content
            config2: Second config content
            
        Returns:
            Differences summary
        """
        import difflib
        
        lines1 = config1.splitlines(keepends=True)
        lines2 = config2.splitlines(keepends=True)
        
        diff = list(difflib.unified_diff(
            lines1, lines2,
            fromfile='previous_config',
            tofile='new_config',
            lineterm=''
        ))
        
        return '\n'.join(diff[:100])  # Limit diff size
    
    def _extract_keywords(
        self,
        errors: List[str],
        description: Optional[str]
    ) -> List[str]:
        """
        Extract keywords for historical search.
        
        Args:
            errors: List of error messages
            description: Issue description
            
        Returns:
            List of keywords
        """
        import re
        
        keywords = set()
        
        # Extract from errors
        for error in errors[:10]:  # Use first 10 errors
            # Extract exception types
            exception_match = re.search(r'(\w+Exception|\w+Error)', error)
            if exception_match:
                keywords.add(exception_match.group(1))
            
            # Extract important words (3+ chars, not common words)
            words = re.findall(r'\b[A-Z][a-z]{2,}\b', error)
            keywords.update(words[:3])
        
        # Extract from description
        if description:
            words = re.findall(r'\b\w{4,}\b', description)
            keywords.update(words[:5])
        
        return list(keywords)[:10]  # Limit to 10 keywords
    
    async def _search_historical_defects(
        self,
        keywords: List[str],
        folder_path: str
    ) -> List[Dict[str, Any]]:
        """
        Search historical defects.
        
        Args:
            keywords: Keywords to search
            folder_path: Historical defects folder
            
        Returns:
            List of matching defects
        """
        try:
            result = await self.mcp_client.search_defects(
                keywords=keywords,
                folder_path=folder_path
            )
            
            if result.get('success'):
                return result.get('matches', [])[:5]  # Top 5 matches
            
            return []
        
        except Exception as e:
            logger.error(f"Error searching historical defects: {e}")
            return []
    
    async def check_server_health(self) -> bool:
        """
        Check if MCP server is healthy.
        
        Returns:
            True if server is healthy
        """
        return await self.mcp_client.health_check()
    
    async def check_ollama_connection(self) -> tuple[bool, str]:
        """
        Check if Ollama is connected and accessible.
        Only works if using Ollama provider.
        
        Returns:
            Tuple of (is_connected, message)
        """
        if isinstance(self.llm, OllamaProvider):
            return await self.llm.check_connection()
        else:
            return False, "Not using Ollama provider"

