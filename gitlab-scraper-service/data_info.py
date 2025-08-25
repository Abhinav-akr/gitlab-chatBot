"""
Utility script to show information about the scraped data files.
"""

import json
import os
from config import HANDBOOK_OUTPUT_DIR, DIRECTIONS_OUTPUT_DIR, HANDBOOK_OUTPUT_FILE, DIRECTIONS_OUTPUT_FILE


def get_file_info(file_path):
    """Get information about a JSON data file."""
    if not os.path.exists(file_path):
        return None
    
    try:
        file_size = os.path.getsize(file_path)
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        pages = data.get('pages', [])
        metadata = data.get('metadata', {})
        
        # Calculate content statistics
        total_content_length = sum(len(page.get('content', '')) for page in pages)
        avg_content_length = total_content_length / len(pages) if pages else 0
        
        # Count by source type
        source_types = {}
        for page in pages:
            source_type = page.get('source_type', 'unknown')
            source_types[source_type] = source_types.get(source_type, 0) + 1
        
        return {
            'file_path': file_path,
            'file_size_mb': file_size / (1024 * 1024),
            'total_pages': len(pages),
            'total_content_length': total_content_length,
            'avg_content_length': avg_content_length,
            'source_types': source_types,
            'scraped_at': metadata.get('scraping_completed_at', 'Unknown'),
            'version': metadata.get('version', 'Unknown')
        }
    except Exception as e:
        return {'error': str(e)}


def main():
    """Display information about scraped data files."""
    print("=" * 60)
    print("GITLAB SCRAPED DATA INFORMATION")
    print("=" * 60)
    
    # Handbook data
    handbook_path = os.path.join(HANDBOOK_OUTPUT_DIR, HANDBOOK_OUTPUT_FILE)
    print(f"\n📄 HANDBOOK DATA:")
    print(f"   File: {handbook_path}")
    
    handbook_info = get_file_info(handbook_path)
    if handbook_info:
        if 'error' in handbook_info:
            print(f"   ❌ Error: {handbook_info['error']}")
        else:
            print(f"   ✅ Status: File exists")
            print(f"   📊 Size: {handbook_info['file_size_mb']:.1f} MB")
            print(f"   📄 Pages: {handbook_info['total_pages']:,}")
            print(f"   📝 Avg content: {handbook_info['avg_content_length']:,.0f} chars")
            print(f"   🕒 Last scraped: {handbook_info['scraped_at']}")
            print(f"   📋 Source types: {handbook_info['source_types']}")
    else:
        print(f"   ❌ Status: File not found")
    
    # Directions data
    directions_path = os.path.join(DIRECTIONS_OUTPUT_DIR, DIRECTIONS_OUTPUT_FILE)
    print(f"\n🌐 DIRECTIONS DATA:")
    print(f"   File: {directions_path}")
    
    directions_info = get_file_info(directions_path)
    if directions_info:
        if 'error' in directions_info:
            print(f"   ❌ Error: {directions_info['error']}")
        else:
            print(f"   ✅ Status: File exists")
            print(f"   📊 Size: {directions_info['file_size_mb']:.1f} MB")
            print(f"   📄 Pages: {directions_info['total_pages']:,}")
            print(f"   📝 Avg content: {directions_info['avg_content_length']:,.0f} chars")
            print(f"   🕒 Last scraped: {directions_info['scraped_at']}")
            print(f"   📋 Source types: {directions_info['source_types']}")
    else:
        print(f"   ❌ Status: File not found")
    
    # Summary
    total_pages = 0
    total_size = 0
    
    if handbook_info and 'total_pages' in handbook_info:
        total_pages += handbook_info['total_pages']
        total_size += handbook_info['file_size_mb']
    
    if directions_info and 'total_pages' in directions_info:
        total_pages += directions_info['total_pages']
        total_size += directions_info['file_size_mb']
    
    if total_pages > 0:
        print(f"\n📊 COMBINED SUMMARY:")
        print(f"   Total pages: {total_pages:,}")
        print(f"   Total size: {total_size:.1f} MB")
        print(f"   Data ready for RAG integration: ✅")
    else:
        print(f"\n❌ No data found. Run the scraper first:")
        print(f"   python scraper.py --directions-only")
    
    print("=" * 60)


if __name__ == "__main__":
    main()
