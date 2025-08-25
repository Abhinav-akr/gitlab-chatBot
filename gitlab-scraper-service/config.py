"""
Configuration settings for the GitLab Handbook scraper.
"""

# Base URLs to scrape (only directions now)
BASE_URLS = [
    "https://about.gitlab.com/direction/"
]

# Handbook URL handling
HANDBOOK_BASE_URL = "https://handbook.gitlab.com"

# GitLab Handbook Repository
HANDBOOK_REPO_URL = "https://gitlab.com/gitlab-com/content-sites/handbook.git"
HANDBOOK_CLONE_DIR = "gitlab-handbook-repo"

# Request settings
REQUEST_DELAY = 1.0  # Delay between requests in seconds
REQUEST_TIMEOUT = 30  # Request timeout in seconds
MAX_RETRIES = 3

# Output settings
BASE_OUTPUT_DIR = "scraped_data"
HANDBOOK_OUTPUT_DIR = "scraped_data/handbook"
DIRECTIONS_OUTPUT_DIR = "scraped_data/directions"

# Output files
HANDBOOK_OUTPUT_FILE = "gitlab_handbook_data.json"
DIRECTIONS_OUTPUT_FILE = "gitlab_directions_data.json"
LOG_FILE = "scraper.log"

# Backward compatibility
OUTPUT_DIR = BASE_OUTPUT_DIR
OUTPUT_FILE = HANDBOOK_OUTPUT_FILE

# Scraping settings
MAX_DEPTH = 10  # Maximum recursion depth
USER_AGENT = "GitLab-Handbook-Bot/1.0 (Educational Purpose)"

# URL filtering patterns
ALLOWED_DOMAINS = ["handbook.gitlab.com", "about.gitlab.com"]
EXCLUDED_PATTERNS = [
    "/edit",
    "/raw",
    "/blame",
    "/commits",
    "/merge_requests",
    "/issues",
    ".pdf",
    ".jpg",
    ".png",
    ".gif",
    ".svg",
    "/api/",
    "javascript:",
    "mailto:",
    "#"
]

# Content extraction settings
MIN_CONTENT_LENGTH = 100  # Minimum content length to save
