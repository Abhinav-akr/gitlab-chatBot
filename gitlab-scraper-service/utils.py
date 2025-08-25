"""
Utility functions for the GitLab Handbook scraper.
"""

import os
import logging
import time
import validators
from urllib.parse import urljoin, urlparse
from typing import List, Set
from config import LOG_FILE, OUTPUT_DIR, ALLOWED_DOMAINS, EXCLUDED_PATTERNS


def setup_logging() -> logging.Logger:
    """Set up logging configuration."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(LOG_FILE),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)


def setup_output_directory() -> None:
    """Create output directory if it doesn't exist."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def is_valid_url(url: str) -> bool:
    """Check if URL is valid and should be scraped."""
    if not validators.url(url):
        return False
    
    parsed_url = urlparse(url)
    
    # Check if domain is allowed
    if parsed_url.netloc not in ALLOWED_DOMAINS:
        return False
    
    # Check if URL contains excluded patterns
    for pattern in EXCLUDED_PATTERNS:
        if pattern in url:
            return False
    
    return True


def normalize_url(url: str, base_url: str = None) -> str:
    """Normalize URL by removing fragments and making it absolute."""
    if base_url:
        url = urljoin(base_url, url)
    
    # Remove fragment
    parsed = urlparse(url)
    normalized = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
    if parsed.query:
        normalized += f"?{parsed.query}"
    
    return normalized


def extract_domain_urls(urls: List[str], base_url: str) -> Set[str]:
    """Extract and filter URLs that belong to allowed domains."""
    valid_urls = set()
    
    for url in urls:
        normalized_url = normalize_url(url, base_url)
        if is_valid_url(normalized_url):
            valid_urls.add(normalized_url)
    
    return valid_urls


def rate_limit(delay: float) -> None:
    """Add delay between requests."""
    time.sleep(delay)


def clean_text(text: str) -> str:
    """Clean and normalize extracted text."""
    if not text:
        return ""
    
    # Remove extra whitespace and normalize line breaks
    cleaned = " ".join(text.split())
    return cleaned.strip()



