"""
Defect repository management for searching and storing historical defects.
"""
import os
import json
import re
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class DefectRepository:
    """Manages historical defect data storage and retrieval."""
    
    def __init__(self, repository_path: str = "./defect_repository"):
        """
        Initialize defect repository.
        
        Args:
            repository_path: Path to store defect data
        """
        self.repository_path = Path(repository_path)
        self.repository_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Initialized defect repository at: {self.repository_path}")
    
    def save_defect(self, defect_data: Dict[str, Any], defect_id: Optional[str] = None) -> str:
        """
        Save defect analysis to repository.
        
        Args:
            defect_data: Defect analysis data
            defect_id: Optional custom defect ID
            
        Returns:
            Defect ID
        """
        try:
            if not defect_id:
                timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
                defect_id = f"defect_{timestamp}"
            
            defect_file = self.repository_path / f"{defect_id}.json"
            
            # Add metadata
            defect_data['defect_id'] = defect_id
            defect_data['saved_at'] = datetime.utcnow().isoformat()
            
            with open(defect_file, 'w', encoding='utf-8') as f:
                json.dump(defect_data, f, indent=2, default=str)
            
            logger.info(f"Saved defect: {defect_id}")
            return defect_id
            
        except Exception as e:
            logger.error(f"Error saving defect: {e}")
            raise
    
    def load_defect(self, defect_id: str) -> Optional[Dict[str, Any]]:
        """
        Load defect data by ID.
        
        Args:
            defect_id: Defect ID
            
        Returns:
            Defect data or None if not found
        """
        try:
            defect_file = self.repository_path / f"{defect_id}.json"
            
            if not defect_file.exists():
                logger.warning(f"Defect not found: {defect_id}")
                return None
            
            with open(defect_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            logger.info(f"Loaded defect: {defect_id}")
            return data
            
        except Exception as e:
            logger.error(f"Error loading defect {defect_id}: {e}")
            return None
    
    def search_defects(self, keywords: List[str], folder_path: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Search defects by keywords.
        
        Args:
            keywords: List of keywords to search for
            folder_path: Optional specific folder to search in
            
        Returns:
            List of matching defects with relevance scores
        """
        try:
            search_path = Path(folder_path) if folder_path else self.repository_path
            
            if not search_path.exists():
                logger.warning(f"Search path does not exist: {search_path}")
                return []
            
            matches = []
            
            # Search in JSON files
            for json_file in search_path.glob("**/*.json"):
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    # Convert data to searchable text
                    searchable_text = json.dumps(data, default=str).lower()
                    
                    # Calculate relevance score
                    relevance_score = 0
                    matched_keywords = []
                    
                    for keyword in keywords:
                        keyword_lower = keyword.lower()
                        count = searchable_text.count(keyword_lower)
                        if count > 0:
                            relevance_score += count
                            matched_keywords.append(keyword)
                    
                    if relevance_score > 0:
                        matches.append({
                            'file_path': str(json_file),
                            'defect_id': data.get('defect_id', json_file.stem),
                            'relevance_score': relevance_score,
                            'matched_keywords': matched_keywords,
                            'root_cause': data.get('root_cause', 'N/A'),
                            'issue_category': data.get('issue_category', 'N/A'),
                            'suggested_fixes': data.get('suggested_fixes', []),
                            'timestamp': data.get('saved_at', 'N/A')
                        })
                
                except Exception as e:
                    logger.warning(f"Error processing file {json_file}: {e}")
                    continue
            
            # Sort by relevance score
            matches.sort(key=lambda x: x['relevance_score'], reverse=True)
            
            logger.info(f"Found {len(matches)} matching defects for keywords: {keywords}")
            return matches
            
        except Exception as e:
            logger.error(f"Error searching defects: {e}")
            return []
    
    def list_all_defects(self) -> List[Dict[str, Any]]:
        """
        List all defects in repository.
        
        Returns:
            List of defect summaries
        """
        try:
            defects = []
            
            for json_file in self.repository_path.glob("*.json"):
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    defects.append({
                        'defect_id': data.get('defect_id', json_file.stem),
                        'issue_category': data.get('issue_category', 'N/A'),
                        'risk_level': data.get('risk_level', 'N/A'),
                        'timestamp': data.get('saved_at', 'N/A'),
                        'root_cause_summary': data.get('root_cause', 'N/A')[:100] + '...'
                    })
                
                except Exception as e:
                    logger.warning(f"Error processing file {json_file}: {e}")
                    continue
            
            # Sort by timestamp (newest first)
            defects.sort(key=lambda x: x['timestamp'], reverse=True)
            
            logger.info(f"Listed {len(defects)} defects")
            return defects
            
        except Exception as e:
            logger.error(f"Error listing defects: {e}")
            return []
    
    def find_similar_defects(self, error_text: str, top_n: int = 5) -> List[Dict[str, Any]]:
        """
        Find similar defects based on error text.
        
        Args:
            error_text: Error text to match against
            top_n: Number of top matches to return
            
        Returns:
            List of similar defects with similarity scores
        """
        try:
            from difflib import SequenceMatcher
            
            similar_defects = []
            error_text_lower = error_text.lower()
            
            for json_file in self.repository_path.glob("*.json"):
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    # Compare with root cause and error descriptions
                    root_cause = data.get('root_cause', '').lower()
                    
                    similarity = SequenceMatcher(None, error_text_lower, root_cause).ratio()
                    
                    if similarity > 0.3:  # Threshold for similarity
                        similar_defects.append({
                            'defect_id': data.get('defect_id', json_file.stem),
                            'similarity_score': similarity,
                            'root_cause': data.get('root_cause', 'N/A'),
                            'suggested_fixes': data.get('suggested_fixes', []),
                            'issue_category': data.get('issue_category', 'N/A')
                        })
                
                except Exception as e:
                    logger.warning(f"Error processing file {json_file}: {e}")
                    continue
            
            # Sort by similarity score
            similar_defects.sort(key=lambda x: x['similarity_score'], reverse=True)
            
            result = similar_defects[:top_n]
            logger.info(f"Found {len(result)} similar defects")
            return result
            
        except Exception as e:
            logger.error(f"Error finding similar defects: {e}")
            return []


