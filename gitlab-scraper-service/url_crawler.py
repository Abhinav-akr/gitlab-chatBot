"""
URL crawler module for discovering and managing URLs to scrape.
"""

import logging
from typing import Set, List, Deque
from collections import deque
from urllib.parse import urlparse
from utils import is_valid_url, normalize_url
from config import MAX_DEPTH, ALLOWED_DOMAINS, HANDBOOK_BASE_URL


class URLCrawler:
    """Manage URL discovery and crawling queue."""
    
    # Crawling boundary constants
    ALLOWED_DOMAIN = "about.gitlab.com"
    ALLOWED_PATH_PREFIX = "/direction/"
    HANDBOOK_BASE_URL = "https://handbook.gitlab.com"
    
    def __init__(self, start_urls: List[str]):
        self.logger = logging.getLogger(__name__)
        self.start_urls = start_urls
        self.url_queue: Deque[tuple] = deque()
        self.visited_urls: Set[str] = set()
        self.failed_urls: Set[str] = set()
        
        # Initialize queue with start URLs
        for url in start_urls:
            if is_valid_url(url):
                self.url_queue.append((url, 0))  # (url, depth)
                self.logger.info(f"Added start URL: {url}")
    
    def add_discovered_urls(self, urls: List[str], current_depth: int) -> int:
        """
        Add newly discovered URLs to the crawling queue.
        
        Args:
            urls: List of URLs discovered on a page
            current_depth: Current crawling depth
            
        Returns:
            Number of new URLs added
        """
        added_count = 0
        next_depth = current_depth + 1
        
        if next_depth > MAX_DEPTH:
            self.logger.debug(f"Maximum depth {MAX_DEPTH} reached, skipping URLs")
            return 0
        
        for url in urls:
            normalized_url = normalize_url(url)
            
            if not is_valid_url(normalized_url):
                continue
            
            # Skip handbook URLs - we already have this data
            if normalized_url.startswith(HANDBOOK_BASE_URL):
                self.logger.info(f"Skipping known handbook URL: {normalized_url}")
                continue
            
            if normalized_url in self.visited_urls or normalized_url in self.failed_urls:
                continue
            
            # Check if URL is already in queue
            if any(queued_url == normalized_url for queued_url, _ in self.url_queue):
                continue
            
            self.url_queue.append((normalized_url, next_depth))
            added_count += 1
            self.logger.debug(f"Added URL at depth {next_depth}: {normalized_url}")
        
        return added_count
    
    def is_within_scope(self, url: str) -> bool:
        """
        Check if a URL is within the allowed crawling scope.
        
        Args:
            url: URL to validate
            
        Returns:
            True if URL is within scope, False otherwise
        """
        try:
            parsed_url = urlparse(url)
            
            # Check 1: Domain Check
            if parsed_url.netloc != self.ALLOWED_DOMAIN:
                return False
            
            # Check 2: Path Check  
            if not parsed_url.path.startswith(self.ALLOWED_PATH_PREFIX):
                return False
            
            # Check 3: Exclude Handbook (redundant but explicit)
            if url.startswith(self.HANDBOOK_BASE_URL):
                return False
            
            return True
            
        except Exception as e:
            self.logger.warning(f"Error validating URL scope for {url}: {e}")
            return False
    
    def get_next_url(self) -> tuple:
        """
        Get the next URL to crawl from the queue.
        
        Returns:
            Tuple of (url, depth) or (None, None) if queue is empty
        """
        if not self.url_queue:
            return None, None
        
        return self.url_queue.popleft()
    
    def mark_visited(self, url: str) -> None:
        """Mark a URL as visited."""
        self.visited_urls.add(url)
        self.logger.debug(f"Marked as visited: {url}")
    
    def mark_failed(self, url: str) -> None:
        """Mark a URL as failed."""
        self.failed_urls.add(url)
        self.logger.warning(f"Marked as failed: {url}")
    
    def get_queue_status(self) -> dict:
        """Get current status of the crawling queue."""
        return {
            'queue_size': len(self.url_queue),
            'visited_count': len(self.visited_urls),
            'failed_count': len(self.failed_urls),
            'total_discovered': len(self.visited_urls) + len(self.failed_urls) + len(self.url_queue)
        }
    
    def is_queue_empty(self) -> bool:
        """Check if the crawling queue is empty."""
        return len(self.url_queue) == 0
    
    def get_domain_distribution(self) -> dict:
        """Get distribution of URLs by domain."""
        domain_counts = {}
        
        all_urls = list(self.visited_urls) + list(self.failed_urls) + [url for url, _ in self.url_queue]
        
        for url in all_urls:
            domain = urlparse(url).netloc
            domain_counts[domain] = domain_counts.get(domain, 0) + 1
        
        return domain_counts
    

