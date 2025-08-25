"""
Web client module for making HTTP requests with proper error handling and rate limiting.
"""

import requests
import time
import logging
import urllib3
from typing import Optional
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from config import REQUEST_DELAY, REQUEST_TIMEOUT, MAX_RETRIES, USER_AGENT

# Disable SSL warnings for development/testing
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class WebClient:
    """HTTP client with built-in rate limiting and retry logic."""
    
    def __init__(self):
        self.session = requests.Session()
        self.logger = logging.getLogger(__name__)
        self._setup_session()
        self.last_request_time = 0
    
    def _setup_session(self) -> None:
        """Configure session with retry strategy and headers."""
        retry_strategy = Retry(
            total=MAX_RETRIES,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        self.session.headers.update({
            'User-Agent': USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
    
    def _rate_limit(self) -> None:
        """Ensure proper delay between requests."""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        
        if time_since_last_request < REQUEST_DELAY:
            sleep_time = REQUEST_DELAY - time_since_last_request
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def get(self, url: str) -> Optional[requests.Response]:
        """
        Make a GET request with rate limiting and error handling.
        
        Args:
            url: The URL to fetch
            
        Returns:
            Response object if successful, None otherwise
        """
        self._rate_limit()
        
        try:
            self.logger.info(f"Fetching: {url}")
            response = self.session.get(url, timeout=REQUEST_TIMEOUT, verify=False)
            response.raise_for_status()
            return response
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error fetching {url}: {e}")
            return None
    
    def close(self) -> None:
        """Close the session."""
        self.session.close()
