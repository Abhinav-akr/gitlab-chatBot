"""
Data storage module for saving scraped content in structured formats.
"""

import json
import os
import logging
from typing import Dict, List, Any
from datetime import datetime
from config import (
    BASE_OUTPUT_DIR, HANDBOOK_OUTPUT_DIR, DIRECTIONS_OUTPUT_DIR, 
    HANDBOOK_OUTPUT_FILE, DIRECTIONS_OUTPUT_FILE
)


class DataStorage:
    """Handle data storage operations for scraped content."""
    
    def __init__(self, source_type: str = "handbook"):
        self.logger = logging.getLogger(__name__)
        self.data = []
        self.urls_seen = set()
        self.source_type = source_type
        
        # Set output directory and file based on source type
        if source_type == "handbook":
            self.output_dir = HANDBOOK_OUTPUT_DIR
            self.output_file = HANDBOOK_OUTPUT_FILE
        elif source_type == "directions":
            self.output_dir = DIRECTIONS_OUTPUT_DIR
            self.output_file = DIRECTIONS_OUTPUT_FILE
        else:
            self.output_dir = BASE_OUTPUT_DIR
            self.output_file = f"{source_type}_data.json"
        
        self.output_path = os.path.join(self.output_dir, self.output_file)
        
        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)
    
    def add_page_data(self, page_data: Dict[str, Any]) -> bool:
        """
        Add page data to the storage.
        
        Args:
            page_data: Dictionary containing page content and metadata
            
        Returns:
            True if data was added, False if it was a duplicate
        """
        url = page_data.get('url')
        if not url:
            self.logger.warning("Page data missing URL")
            return False
        
        if url in self.urls_seen:
            self.logger.debug(f"Skipping duplicate URL: {url}")
            return False
        
        # Add timestamp
        page_data['scraped_at'] = datetime.utcnow().isoformat()
        
        # Add content length for filtering
        content = page_data.get('content', '')
        page_data['content_length'] = len(content)
        
        self.data.append(page_data)
        self.urls_seen.add(url)
        
        self.logger.info(f"Added page data for: {url}")
        return True
    
    def save_to_file(self) -> None:
        """Save all collected data to JSON file."""
        try:
            output_data = {
                'metadata': {
                    'total_pages': len(self.data),
                    'scraping_completed_at': datetime.utcnow().isoformat(),
                    'version': '1.0'
                },
                'pages': self.data
            }
            
            with open(self.output_path, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Saved {len(self.data)} pages to {self.output_path}")
            
        except Exception as e:
            self.logger.error(f"Error saving data to file: {e}")
    

    
    def load_existing_data(self) -> None:
        """Load existing data if available."""
        if os.path.exists(self.output_path):
            try:
                with open(self.output_path, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
                
                if 'pages' in existing_data:
                    self.data = existing_data['pages']
                    self.urls_seen = {page['url'] for page in self.data}
                    self.logger.info(f"Loaded {len(self.data)} existing pages")
                
            except Exception as e:
                self.logger.error(f"Error loading existing data: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about collected data."""
        if not self.data:
            return {'total_pages': 0}
        
        total_content_length = sum(page.get('content_length', 0) for page in self.data)
        avg_content_length = total_content_length / len(self.data) if self.data else 0
        
        return {
            'total_pages': len(self.data),
            'total_content_length': total_content_length,
            'average_content_length': avg_content_length,
            'urls_with_content': len([p for p in self.data if p.get('content_length', 0) > 0])
        }
