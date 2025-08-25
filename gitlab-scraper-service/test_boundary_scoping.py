"""
Test script for boundary scoping functionality.
"""

from url_crawler import URLCrawler


def test_boundary_scoping():
    """Test the boundary scoping functionality."""
    print("Testing boundary scoping for GitLab Directions...")
    
    # Create test URLs - mix of valid and invalid
    test_urls = [
        # Valid URLs (should pass)
        "https://about.gitlab.com/direction/",
        "https://about.gitlab.com/direction/security/",
        "https://about.gitlab.com/direction/ai-powered/duo_chat/",
        "https://about.gitlab.com/direction/analytics/",
        
        # Invalid URLs (should fail)
        "https://about.gitlab.com/blog/2024/01/01/some-post/",  # Blog
        "https://about.gitlab.com/company/",                   # Company
        "https://about.gitlab.com/customers/",                 # Customers
        "https://handbook.gitlab.com/handbook/marketing/",     # Handbook
        "https://docs.gitlab.com/ee/",                         # Docs
        "https://gitlab.com/gitlab-org/",                      # GitLab.com
        "https://example.com/",                                # External
        "https://about.gitlab.com/",                           # Root (no /direction/)
        "https://about.gitlab.com/pricing/",                  # Pricing
    ]
    
    # Create URLCrawler instance
    crawler = URLCrawler(["https://about.gitlab.com/direction/"])
    
    print("\n=== Boundary Scoping Test Results ===")
    
    valid_count = 0
    invalid_count = 0
    
    for url in test_urls:
        is_valid = crawler.is_within_scope(url)
        status = "✅ VALID" if is_valid else "❌ INVALID"
        print(f"{status}: {url}")
        
        if is_valid:
            valid_count += 1
        else:
            invalid_count += 1
    
    print(f"\n=== Summary ===")
    print(f"Total URLs tested: {len(test_urls)}")
    print(f"Valid (in-scope): {valid_count}")
    print(f"Invalid (out-of-scope): {invalid_count}")
    
    # Expected results
    expected_valid = 4  # The 4 directions URLs
    expected_invalid = len(test_urls) - expected_valid
    
    print(f"\n=== Validation ===")
    if valid_count == expected_valid and invalid_count == expected_invalid:
        print("🎉 Boundary scoping is working correctly!")
        return True
    else:
        print(f"❌ Boundary scoping failed!")
        print(f"Expected {expected_valid} valid, got {valid_count}")
        print(f"Expected {expected_invalid} invalid, got {invalid_count}")
        return False


def test_scope_constants():
    """Test that the scope constants are set correctly."""
    print("\n" + "="*50)
    print("Testing scope constants...")
    
    crawler = URLCrawler(["https://about.gitlab.com/direction/"])
    
    print(f"ALLOWED_DOMAIN: {crawler.ALLOWED_DOMAIN}")
    print(f"ALLOWED_PATH_PREFIX: {crawler.ALLOWED_PATH_PREFIX}")
    print(f"HANDBOOK_BASE_URL: {crawler.HANDBOOK_BASE_URL}")
    
    # Verify constants
    assert crawler.ALLOWED_DOMAIN == "about.gitlab.com"
    assert crawler.ALLOWED_PATH_PREFIX == "/direction/"
    assert crawler.HANDBOOK_BASE_URL == "https://handbook.gitlab.com"
    
    print("✅ All constants are set correctly!")
    return True


def main():
    """Run all boundary scoping tests."""
    print("=" * 60)
    print("TESTING BOUNDARY SCOPING")
    print("=" * 60)
    
    # Test 1: Scope constants
    test1_passed = test_scope_constants()
    
    # Test 2: Boundary scoping
    test2_passed = test_boundary_scoping()
    
    # Summary
    print("\n" + "=" * 60)
    if test1_passed and test2_passed:
        print("🎉 ALL TESTS PASSED!")
        print("Boundary scoping is working correctly.")
        print("\nThe scraper will now only crawl GitLab Directions pages.")
        print("\nNext step: Clear existing data and run full scraping:")
        print("rm scraped_data/directions/gitlab_directions_data.json")
        print("python scraper.py --directions-only")
    else:
        print("❌ SOME TESTS FAILED")
        print("Please check the implementation above.")
    print("=" * 60)


if __name__ == "__main__":
    main()
