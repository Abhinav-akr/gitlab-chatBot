"""
Test script for the hybrid GitLab scraper (handbook + directions).
"""

import logging
import os
from scraper import GitLabHandbookScraper
from git_cloner import GitCloner
from markdown_parser import MarkdownParser


def test_git_cloning():
    """Test Git repository cloning."""
    print("Testing Git repository cloning...")
    
    cloner = GitCloner()
    
    # Clean up any existing repository
    cloner.cleanup_repo()
    
    # Test cloning
    success = cloner.clone_or_update_repo()
    
    if success:
        print("✓ Successfully cloned repository")
        
        # Get repo info
        repo_info = cloner.get_repo_info()
        if repo_info:
            print(f"  Repository path: {repo_info['repo_path']}")
            print(f"  Latest commit: {repo_info['latest_commit_hash']}")
            print(f"  Commit date: {repo_info['latest_commit_date']}")
            print(f"  Branch: {repo_info['branch']}")
        
        # Check if repository directory exists and has content
        if os.path.exists(cloner.repo_path):
            file_count = sum(len(files) for _, _, files in os.walk(cloner.repo_path))
            print(f"  Total files in repository: {file_count}")
        
    else:
        print("✗ Failed to clone repository")
    
    return success


def test_markdown_parsing():
    """Test markdown file parsing."""
    print("\nTesting markdown parsing...")
    
    parser = MarkdownParser()
    
    # Get parsing statistics
    stats = parser.get_parsing_statistics()
    print(f"  Found {stats['total_markdown_files']} markdown files")
    print(f"  Total size: {stats['total_size_bytes']} bytes")
    
    if stats['total_markdown_files'] == 0:
        print("✗ No markdown files found")
        return False
    
    # Parse a few files as test
    count = 0
    for markdown_data in parser.parse_all_files():
        if count >= 3:  # Test only first 3 files
            break
        
        print(f"\n  File {count + 1}:")
        print(f"    Title: {markdown_data.get('title', 'N/A')}")
        print(f"    Content length: {len(markdown_data.get('content', ''))}")
        print(f"    Headings: {len(markdown_data.get('headings', []))}")
        print(f"    File path: {markdown_data.get('relative_path', 'N/A')}")
        
        count += 1
    
    print(f"✓ Successfully parsed {count} sample markdown files")
    return True


def test_hybrid_scraper():
    """Test the hybrid scraper with limited data."""
    print("\nTesting hybrid scraper (handbook only, limited)...")
    
    scraper = GitLabHandbookScraper()
    
    try:
        # Test only handbook processing (skip directions)
        scraper.run(skip_directions=True)
        
        # Check results from handbook storage
        handbook_stats = scraper.handbook_storage.get_statistics()
        directions_stats = scraper.directions_storage.get_statistics()
        
        print(f"✓ Processed data successfully:")
        print(f"  📄 Handbook pages: {handbook_stats['total_pages']}")
        print(f"  🌐 Directions pages: {directions_stats['total_pages']}")
        print(f"  📊 Total pages: {handbook_stats['total_pages'] + directions_stats['total_pages']}")
        
        if handbook_stats['total_pages'] > 0:
            print(f"  Handbook avg content length: {handbook_stats.get('average_content_length', 0):.0f} chars")
            print(f"  Handbook saved to: {scraper.handbook_storage.output_path}")
        
        return True
        
    except Exception as e:
        print(f"✗ Error during hybrid scraping: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("TESTING HYBRID GITLAB SCRAPER")
    print("=" * 60)
    
    # Set up logging
    logging.basicConfig(level=logging.WARNING)  # Reduce log noise for testing
    
    all_tests_passed = True
    
    # Test 1: Git cloning
    if not test_git_cloning():
        all_tests_passed = False
    
    # Test 2: Markdown parsing (only if cloning succeeded)
    if all_tests_passed and not test_markdown_parsing():
        all_tests_passed = False
    
    # Test 3: Hybrid scraper (only if previous tests passed)
    if all_tests_passed and not test_hybrid_scraper():
        all_tests_passed = False
    
    # Final result
    print("\n" + "=" * 60)
    if all_tests_passed:
        print("🎉 ALL TESTS PASSED!")
        print("The hybrid scraper is ready to use.")
        print("\nNext steps:")
        print("1. Run directions scraping: python scraper.py --directions-only")
        print("   (Handbook already processed and saved to scraped_data/handbook/)")
        print("2. Run both sources: python scraper.py")
        print("3. Data will be in separate directories:")
        print("   📄 Handbook: scraped_data/handbook/gitlab_handbook_data.json")
        print("   🌐 Directions: scraped_data/directions/gitlab_directions_data.json")
    else:
        print("❌ SOME TESTS FAILED")
        print("Please check the error messages above and fix issues before proceeding.")
    print("=" * 60)


if __name__ == "__main__":
    main()
