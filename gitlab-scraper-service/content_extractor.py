"""
Content extraction module for parsing HTML and extracting meaningful content.
"""

import logging
from bs4 import BeautifulSoup, Comment
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse
from utils import clean_text, extract_domain_urls
from config import MIN_CONTENT_LENGTH, HANDBOOK_BASE_URL


class ContentExtractor:
    """Extract and clean content from HTML pages."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def extract_content(self, html: str, url: str) -> Dict[str, any]:
        """
        Extract meaningful content from HTML.
        
        Args:
            html: Raw HTML content
            url: Source URL
            
        Returns:
            Dictionary containing extracted content and metadata
        """
        soup = BeautifulSoup(html, 'lxml')
        
        # Remove unwanted elements
        self._remove_unwanted_elements(soup)
        
        # Enrich handbook links before extracting content
        self._enrich_handbook_links(soup, url)
        
        # Extract content
        content_data = {
            'url': url,
            'title': self._extract_title(soup),
            'content': self._extract_main_content(soup),
            'links': self._extract_links(soup, url),
            'headings': self._extract_headings(soup),
            'metadata': self._extract_metadata(soup)
        }
        
        return content_data
    
    def _remove_unwanted_elements(self, soup: BeautifulSoup) -> None:
        """Remove navigation, ads, and other non-content elements."""
        unwanted_selectors = [
            'nav', 'header', 'footer', 'aside',
            '.nav', '.navigation', '.menu', '.sidebar',
            '.advertisement', '.ad', '.ads',
            '.social', '.share', '.comments',
            'script', 'style', 'noscript',
            '[role="navigation"]', '[role="complementary"]'
        ]
        
        for selector in unwanted_selectors:
            for element in soup.select(selector):
                element.decompose()
        
        # Remove comments
        for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
            comment.extract()
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title."""
        title_tag = soup.find('title')
        if title_tag:
            return clean_text(title_tag.get_text())
        
        # Fallback to h1
        h1_tag = soup.find('h1')
        if h1_tag:
            return clean_text(h1_tag.get_text())
        
        return "Untitled"
    
    def _extract_main_content(self, soup: BeautifulSoup) -> str:
        """Extract main content from the page."""
        # Try to find main content area
        content_selectors = [
            'main', '[role="main"]', '.main-content',
            '.content', '#content', '.post-content',
            '.entry-content', '.article-content'
        ]
        
        main_content = None
        for selector in content_selectors:
            main_content = soup.select_one(selector)
            if main_content:
                break
        
        # If no main content area found, use body
        if not main_content:
            main_content = soup.find('body')
        
        if not main_content:
            return ""
        
        # Extract text while preserving some structure
        content_parts = []
        for element in main_content.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'div']):
            text = clean_text(element.get_text())
            if text and len(text) > 10:
                content_parts.append(text)
        
        content = " ".join(content_parts)
        return content if len(content) >= MIN_CONTENT_LENGTH else ""
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract all valid links from the page."""
        links = []
        for link in soup.find_all('a', href=True):
            href = link['href'].strip()
            if href:
                absolute_url = urljoin(base_url, href)
                links.append(absolute_url)
        
        return list(extract_domain_urls(links, base_url))
    
    def _extract_headings(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract page headings with hierarchy."""
        headings = []
        for heading in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            text = clean_text(heading.get_text())
            if text:
                headings.append({
                    'level': heading.name,
                    'text': text
                })
        return headings
    
    def _extract_metadata(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract page metadata."""
        metadata = {}
        
        # Meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            metadata['description'] = clean_text(meta_desc['content'])
        
        # Meta keywords
        meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
        if meta_keywords and meta_keywords.get('content'):
            metadata['keywords'] = clean_text(meta_keywords['content'])
        
        # Open Graph title
        og_title = soup.find('meta', attrs={'property': 'og:title'})
        if og_title and og_title.get('content'):
            metadata['og_title'] = clean_text(og_title['content'])
        
        return metadata
    
    def _enrich_handbook_links(self, soup: BeautifulSoup, page_url: str) -> None:
        """
        Enrich handbook links by converting them to explicit textual references.
        
        Args:
            soup: BeautifulSoup object to process
            page_url: Current page URL for resolving relative links
        """
        try:
            # Find all anchor tags with href attributes
            for a_tag in soup.find_all('a', href=True):
                href = a_tag['href'].strip()
                if not href:
                    continue
                
                # Resolve relative URLs to absolute URLs
                absolute_url = urljoin(page_url, href)
                
                # Check if this links to the handbook (direct or path-based)
                is_handbook_link = (
                    absolute_url.startswith(HANDBOOK_BASE_URL) or
                    '/handbook/' in absolute_url
                )
                
                if is_handbook_link:
                    # Get the link text
                    link_text = clean_text(a_tag.get_text())
                    if not link_text:
                        link_text = "handbook reference"
                    
                    # Create enriched text replacement
                    enriched_text = f"{link_text} (Reference: The document '{link_text}' is available at {absolute_url})"
                    
                    # Replace the link with enriched text
                    a_tag.replace_with(enriched_text)
                    
                    self.logger.debug(f"Enriched handbook link: {absolute_url}")
        
        except Exception as e:
            self.logger.warning(f"Error enriching handbook links: {e}")
