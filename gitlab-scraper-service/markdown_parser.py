"""
Markdown parser module for extracting content from GitLab handbook markdown files.
"""

import os
import logging
import re
import markdown
from typing import Dict, List, Optional, Generator
from datetime import datetime
from pathlib import Path
from utils import clean_text
from config import HANDBOOK_CLONE_DIR, MIN_CONTENT_LENGTH


class MarkdownParser:
    """Parse markdown files and extract structured content."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.handbook_path = os.path.abspath(HANDBOOK_CLONE_DIR)
        self.markdown_processor = markdown.Markdown(
            extensions=['meta', 'toc', 'tables', 'fenced_code']
        )
    
    def find_markdown_files(self) -> List[str]:
        """
        Find all markdown files in the handbook repository.
        
        Returns:
            List of absolute paths to markdown files
        """
        markdown_files = []
        
        if not os.path.exists(self.handbook_path):
            self.logger.error(f"Handbook directory not found: {self.handbook_path}")
            return markdown_files
        
        # Look for .md and .markdown files
        for root, dirs, files in os.walk(self.handbook_path):
            # Skip .git and other hidden directories
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            for file in files:
                if file.endswith(('.md', '.markdown')):
                    file_path = os.path.join(root, file)
                    markdown_files.append(file_path)
        
        self.logger.info(f"Found {len(markdown_files)} markdown files")
        return markdown_files
    
    def parse_markdown_file(self, file_path: str) -> Optional[Dict]:
        """
        Parse a single markdown file and extract content.
        
        Args:
            file_path: Path to the markdown file
            
        Returns:
            Dictionary containing parsed content and metadata
        """
        try:
            # Read the file
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Parse frontmatter manually (simple approach)
            metadata, markdown_content = self._parse_frontmatter(content)
            
            # Convert markdown to HTML, then extract text
            html_content = self.markdown_processor.convert(markdown_content)
            
            # Extract plain text from HTML
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html_content, 'html.parser')
            plain_text = soup.get_text()
            cleaned_text = clean_text(plain_text)
            
            # Skip files with insufficient content
            if len(cleaned_text) < MIN_CONTENT_LENGTH:
                self.logger.debug(f"Skipping file with insufficient content: {file_path}")
                return None
            
            # Extract headings
            headings = self._extract_headings_from_markdown(markdown_content)
            
            # Generate relative path for URL-like identifier
            relative_path = os.path.relpath(file_path, self.handbook_path)
            url_identifier = f"handbook://{relative_path}"
            
            # Get file stats
            file_stats = os.stat(file_path)
            
            return {
                'url': url_identifier,
                'source_type': 'markdown',
                'file_path': file_path,
                'relative_path': relative_path,
                'title': self._extract_title(metadata, markdown_content, relative_path),
                'content': cleaned_text,
                'raw_markdown': markdown_content,
                'html_content': html_content,
                'frontmatter': metadata,
                'headings': headings,
                'content_length': len(cleaned_text),
                'file_size': file_stats.st_size,
                'last_modified': datetime.fromtimestamp(file_stats.st_mtime).isoformat(),
                'scraped_at': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error parsing markdown file {file_path}: {e}")
            return None
    
    def _extract_title(self, metadata: Dict, content: str, file_path: str) -> str:
        """Extract title from frontmatter, content, or filename."""
        # Try frontmatter first
        title = metadata.get('title') or metadata.get('Title')
        if title:
            return clean_text(str(title))
        
        # Try first H1 heading
        lines = content.split('\n')
        for line in lines[:20]:  # Check first 20 lines
            line = line.strip()
            if line.startswith('# '):
                return clean_text(line[2:])
        
        # Fallback to filename
        filename = os.path.basename(file_path)
        return filename.replace('.md', '').replace('.markdown', '').replace('_', ' ').replace('-', ' ').title()
    
    def _extract_headings_from_markdown(self, content: str) -> List[Dict[str, str]]:
        """Extract headings from markdown content."""
        headings = []
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if line.startswith('#'):
                # Count the number of # to determine level
                level_count = 0
                for char in line:
                    if char == '#':
                        level_count += 1
                    else:
                        break
                
                # Extract heading text
                heading_text = line[level_count:].strip()
                if heading_text:
                    headings.append({
                        'level': f'h{level_count}',
                        'text': clean_text(heading_text)
                    })
        
        return headings
    
    def _parse_frontmatter(self, content: str) -> tuple:
        """
        Parse frontmatter from markdown content manually.
        
        Args:
            content: Raw markdown content
            
        Returns:
            Tuple of (metadata_dict, content_without_frontmatter)
        """
        metadata = {}
        
        # Check if content starts with frontmatter delimiter
        if content.startswith('---\n'):
            parts = content.split('---\n', 2)
            if len(parts) >= 3:
                frontmatter_content = parts[1]
                markdown_content = parts[2]
                
                # Parse YAML-like frontmatter (simple key: value pairs)
                for line in frontmatter_content.split('\n'):
                    line = line.strip()
                    if ':' in line:
                        key, value = line.split(':', 1)
                        key = key.strip()
                        value = value.strip().strip('"\'')
                        if key and value:
                            metadata[key] = value
            else:
                markdown_content = content
        else:
            markdown_content = content
        
        return metadata, markdown_content
    
    def parse_all_files(self) -> Generator[Dict, None, None]:
        """
        Parse all markdown files in the handbook repository.
        
        Yields:
            Dictionary containing parsed content for each file
        """
        markdown_files = self.find_markdown_files()
        
        for file_path in markdown_files:
            parsed_content = self.parse_markdown_file(file_path)
            if parsed_content:
                yield parsed_content
    
    def get_parsing_statistics(self) -> Dict[str, int]:
        """Get statistics about markdown files in the repository."""
        markdown_files = self.find_markdown_files()
        
        total_files = len(markdown_files)
        total_size = 0
        
        for file_path in markdown_files:
            try:
                total_size += os.path.getsize(file_path)
            except OSError:
                continue
        
        return {
            'total_markdown_files': total_files,
            'total_size_bytes': total_size,
            'average_file_size': total_size // total_files if total_files > 0 else 0
        }
