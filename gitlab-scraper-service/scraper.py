"""
Main GitLab Handbook scraper module.
Orchestrates the scraping process using modular components.
"""

import logging
import signal
import sys
from typing import Optional
from tqdm import tqdm

from config import BASE_URLS
from utils import setup_logging, setup_output_directory
from web_client import WebClient
from content_extractor import ContentExtractor
from data_storage import DataStorage
from url_crawler import URLCrawler
from git_cloner import GitCloner
from markdown_parser import MarkdownParser


class GitLabHandbookScraper:
    """Main scraper class that orchestrates the scraping process."""
    
    def __init__(self):
        self.logger = setup_logging()
        self.web_client = WebClient()
        self.content_extractor = ContentExtractor()
        self.url_crawler = URLCrawler(BASE_URLS)
        self.git_cloner = GitCloner()
        self.markdown_parser = MarkdownParser()
        self.should_stop = False
        
        # Data storage instances for different sources
        self.handbook_storage = DataStorage("handbook")
        self.directions_storage = DataStorage("directions")
        self.current_storage = None  # Will be set based on current operation
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle interrupt signals for graceful shutdown."""
        self.logger.info("Received interrupt signal. Saving data and shutting down...")
        self.should_stop = True
    
    def scrape_page(self, url: str) -> Optional[dict]:
        """
        Scrape a single page and extract its content.
        
        Args:
            url: URL to scrape
            
        Returns:
            Dictionary containing page data or None if failed
        """
        response = self.web_client.get(url)
        if not response:
            return None
        
        try:
            # Extract content from HTML
            page_data = self.content_extractor.extract_content(response.text, url)
            
            # Add HTTP status and response info
            page_data['http_status'] = response.status_code
            page_data['content_type'] = response.headers.get('content-type', '')
            page_data['source_type'] = 'web_scraping'
            
            return page_data
            
        except Exception as e:
            self.logger.error(f"Error extracting content from {url}: {e}")
            return None
    
    def process_handbook_markdown(self) -> int:
        """
        Process GitLab handbook markdown files.
        
        Returns:
            Number of markdown files processed
        """
        self.logger.info("Starting handbook markdown processing...")
        
        # Use handbook storage
        self.current_storage = self.handbook_storage
        self.current_storage.load_existing_data()
        
        # Clone or update the repository
        if not self.git_cloner.clone_or_update_repo():
            self.logger.error("Failed to clone/update handbook repository")
            return 0
        
        # Get repository info
        repo_info = self.git_cloner.get_repo_info()
        if repo_info:
            self.logger.info(f"Processing handbook from commit: {repo_info['latest_commit_hash']}")
        
        # Parse markdown files
        processed_count = 0
        
        try:
            # Create progress bar for markdown processing
            markdown_stats = self.markdown_parser.get_parsing_statistics()
            total_files = markdown_stats['total_markdown_files']
            
            with tqdm(total=total_files, desc="Processing markdown files", unit="files") as pbar:
                for markdown_data in self.markdown_parser.parse_all_files():
                    if self.should_stop:
                        break
                    
                    # Add repository information to the data
                    if repo_info:
                        markdown_data['repo_info'] = repo_info
                    
                    # Add to handbook storage
                    if self.current_storage.add_page_data(markdown_data):
                        processed_count += 1
                    
                    pbar.update(1)
                    
                    # Periodic save
                    if processed_count % 100 == 0:
                        self.current_storage.save_to_file()
                        self.logger.info(f"Processed {processed_count} markdown files")
        
        except Exception as e:
            self.logger.error(f"Error processing markdown files: {e}")
        
        self.logger.info(f"Completed processing {processed_count} handbook markdown files")
        return processed_count
    
    def run(self, max_pages: Optional[int] = None, skip_directions: bool = False, skip_handbook: bool = False) -> None:
        """
        Run the hybrid scraping process (directions + handbook).
        
        Args:
            max_pages: Maximum number of pages to scrape from directions (None for unlimited)
            skip_directions: Skip scraping directions pages
            skip_handbook: Skip processing handbook markdown files
        """
        setup_output_directory()
        
        self.logger.info("Starting GitLab hybrid data collection...")
        
        pages_scraped = 0
        markdown_files_processed = 0
        
        try:
            # Phase 1: Process handbook markdown files
            if not skip_handbook:
                self.logger.info("=" * 50)
                self.logger.info("PHASE 1: Processing GitLab Handbook (Markdown)")
                self.logger.info("=" * 50)
                markdown_files_processed = self.process_handbook_markdown()
                
                if not self.should_stop:
                    self.current_storage.save_to_file()
                    self.logger.info("Handbook processing completed, data saved")
            
            # Phase 2: Scrape directions pages
            if not skip_directions and not self.should_stop:
                self.logger.info("=" * 50)
                self.logger.info("PHASE 2: Scraping GitLab Directions (Web)")
                self.logger.info("=" * 50)
                self.logger.info(f"Starting URLs: {BASE_URLS}")
                
                # Use directions storage
                self.current_storage = self.directions_storage
                self.current_storage.load_existing_data()
                
                # Create progress bar for web scraping
                pbar = tqdm(desc="Scraping directions", unit="pages")
                
                try:
                    while not self.url_crawler.is_queue_empty() and not self.should_stop:
                        # Check max pages limit
                        if max_pages and pages_scraped >= max_pages:
                            self.logger.info(f"Reached maximum pages limit: {max_pages}")
                            break
                        
                        # Get next URL to process
                        url, depth = self.url_crawler.get_next_url()
                        if not url:
                            break
                        
                        # Skip if already processed
                        if url in self.current_storage.urls_seen:
                            self.url_crawler.mark_visited(url)
                            continue
                        
                        # Update progress bar
                        pbar.set_description(f"Scraping depth {depth}")
                        
                        # Scrape the page
                        page_data = self.scrape_page(url)
                        
                        if page_data:
                            # Add page data to directions storage
                            self.current_storage.add_page_data(page_data)
                            
                            # Filter discovered URLs to only include in-scope links
                            discovered_links = page_data.get('links', [])
                            
                            # Apply boundary scoping
                            scoped_links = [
                                link for link in discovered_links 
                                if self.url_crawler.is_within_scope(link)
                            ]
                            
                            # Log how many links were filtered out
                            ignored_count = len(discovered_links) - len(scoped_links)
                            if ignored_count > 0:
                                self.logger.debug(f"Ignored {ignored_count} out-of-scope URLs from {url}")
                            
                            # Add only the scoped links to crawling queue
                            new_urls_count = self.url_crawler.add_discovered_urls(scoped_links, depth)
                            
                            # Mark as visited
                            self.url_crawler.mark_visited(url)
                            
                            pages_scraped += 1
                            pbar.update(1)
                            
                            # Log progress
                            if pages_scraped % 10 == 0:
                                status = self.url_crawler.get_queue_status()
                                self.logger.info(
                                    f"Progress: {pages_scraped} pages scraped, "
                                    f"{status['queue_size']} URLs in queue, "
                                    f"discovered {new_urls_count} new URLs from current page"
                                )
                            
                            # Periodic save
                            if pages_scraped % 50 == 0:
                                self.current_storage.save_to_file()
                                self.logger.info("Periodic save completed")
                        
                        else:
                            # Mark as failed
                            self.url_crawler.mark_failed(url)
                
                finally:
                    pbar.close()
        
        except Exception as e:
            self.logger.error(f"Unexpected error during processing: {e}")
        
        finally:
            # Final save for current storage
            if self.current_storage:
                self.current_storage.save_to_file()
            
            # Print final statistics
            self._print_final_statistics(pages_scraped, markdown_files_processed)
            
            # Close web client
            self.web_client.close()
    
    def _print_final_statistics(self, pages_scraped: int, markdown_files_processed: int = 0) -> None:
        """Print final scraping statistics."""
        crawler_stats = self.url_crawler.get_queue_status()
        domain_dist = self.url_crawler.get_domain_distribution()
        
        # Get stats from both storage instances
        handbook_stats = self.handbook_storage.get_statistics()
        directions_stats = self.directions_storage.get_statistics()
        
        self.logger.info("=" * 60)
        self.logger.info("DATA COLLECTION COMPLETED")
        self.logger.info("=" * 60)
        
        self.logger.info("SUMMARY BY SOURCE:")
        self.logger.info(f"  📄 Handbook (Markdown): {handbook_stats['total_pages']} pages")
        self.logger.info(f"     → Saved to: {self.handbook_storage.output_path}")
        self.logger.info(f"  🌐 Directions (Web): {directions_stats['total_pages']} pages")
        self.logger.info(f"     → Saved to: {self.directions_storage.output_path}")
        self.logger.info(f"  📊 Total pages: {handbook_stats['total_pages'] + directions_stats['total_pages']}")
        
        self.logger.info("\nTHIS SESSION:")
        self.logger.info(f"  Markdown files processed: {markdown_files_processed}")
        self.logger.info(f"  Web pages scraped: {pages_scraped}")
        
        self.logger.info("\nWEB SCRAPING STATS:")
        self.logger.info(f"  URLs visited: {crawler_stats['visited_count']}")
        self.logger.info(f"  URLs failed: {crawler_stats['failed_count']}")
        self.logger.info(f"  URLs remaining in queue: {crawler_stats['queue_size']}")
        
        self.logger.info("\nCONTENT STATS:")
        if handbook_stats['total_pages'] > 0:
            self.logger.info(f"  Handbook avg content length: {handbook_stats.get('average_content_length', 0):.0f} chars")
        if directions_stats['total_pages'] > 0:
            self.logger.info(f"  Directions avg content length: {directions_stats.get('average_content_length', 0):.0f} chars")
        
        if domain_dist:
            self.logger.info("\nDOMAIN DISTRIBUTION:")
            for domain, count in domain_dist.items():
                self.logger.info(f"  {domain}: {count} URLs")


def main():
    """Main entry point for the scraper."""
    import argparse
    
    parser = argparse.ArgumentParser(description="GitLab Hybrid Data Collector (Handbook + Directions)")
    parser.add_argument("--max-pages", type=int, help="Maximum number of direction pages to scrape")
    parser.add_argument("--resume", action="store_true", help="Resume from existing data")
    parser.add_argument("--skip-handbook", action="store_true", help="Skip processing handbook markdown files")
    parser.add_argument("--skip-directions", action="store_true", help="Skip scraping directions pages")
    parser.add_argument("--handbook-only", action="store_true", help="Process only handbook (equivalent to --skip-directions)")
    parser.add_argument("--directions-only", action="store_true", help="Process only directions (equivalent to --skip-handbook)")
    
    args = parser.parse_args()
    
    # Handle convenience flags
    if args.handbook_only:
        args.skip_directions = True
    if args.directions_only:
        args.skip_handbook = True
    
    scraper = GitLabHandbookScraper()
    
    try:
        scraper.run(
            max_pages=args.max_pages,
            skip_directions=args.skip_directions,
            skip_handbook=args.skip_handbook
        )
    except KeyboardInterrupt:
        scraper.logger.info("Data collection interrupted by user")
    except Exception as e:
        scraper.logger.error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
