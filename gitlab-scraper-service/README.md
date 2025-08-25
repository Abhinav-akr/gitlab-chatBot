# GitLab Hybrid Data Collector

A comprehensive, modular Python scraper that intelligently collects GitLab documentation from multiple sources for RAG (Retrieval-Augmented Generation) applications.

## 🎯 Overview

This system combines two data collection strategies:
1. **GitLab Handbook**: Clones the official repository and processes 4,500+ markdown files
2. **GitLab Directions**: Web scrapes `https://about.gitlab.com/direction/` with intelligent link handling

## ✨ Key Features

### **Intelligent Link Handling**
- **Handbook URL Filtering**: Prevents duplicate scraping of handbook content
- **Link Enrichment**: Converts handbook links in directions to explicit references
- **Boundary Scoping**: Only crawls within GitLab directions section

### **Modular Architecture**
- **Separate Data Storage**: Clean separation between handbook and directions data
- **Resume Capability**: Can restart from where it left off
- **Progress Tracking**: Real-time progress bars and detailed logging
- **Error Handling**: Comprehensive error handling and retry logic

### **RAG-Optimized Output**
- **Structured JSON**: Consistent format with rich metadata
- **Content Quality**: Cleaned and processed text with preserved formatting
- **Source Tracking**: Clear distinction between data sources
- **Contextual References**: Explicit cross-references between directions and handbook

## 📁 Project Structure

```
gitlab-chatBot/
├── config.py                    # Configuration settings
├── utils.py                     # Utility functions
├── web_client.py               # HTTP client with rate limiting
├── content_extractor.py        # HTML parsing and link enrichment
├── data_storage.py             # JSON data storage management
├── url_crawler.py              # URL discovery with boundary scoping
├── git_cloner.py               # Git repository management
├── markdown_parser.py          # Markdown file processing
├── scraper.py                  # Main orchestrator
├── test_hybrid_scraper.py      # System tests
├── test_boundary_scoping.py    # Boundary scoping tests
├── data_info.py               # Data inspection utility
└── requirements.txt           # Python dependencies
```

## 🚀 Quick Start

### 1. Installation
```bash
pip install -r requirements.txt
```

### 2. Run Tests
```bash
# Test the complete system
python test_hybrid_scraper.py

# Test boundary scoping
python test_boundary_scoping.py
```

### 3. Collect Data
```bash
# Scrape directions only (recommended first run)
python scraper.py --directions-only

# Process handbook only
python scraper.py --handbook-only

# Run both (hybrid collection)
python scraper.py

# Limited scraping for testing
python scraper.py --directions-only --max-pages 10
```

### 4. Check Results
```bash
python data_info.py
```

## 📊 Data Output

### **Directory Structure**
```
scraped_data/
├── handbook/
│   └── gitlab_handbook_data.json    (4,500+ pages from Git repo)
└── directions/
    └── gitlab_directions_data.json  (Enriched web content)
```

### **JSON Format**
Each page contains rich metadata and content:

```json
{
  "url": "https://about.gitlab.com/direction/security/",
  "source_type": "web_scraping",
  "title": "Security Direction | GitLab",
  "content": "Enhanced with handbook references...",
  "links": ["https://about.gitlab.com/direction/..."],
  "headings": [{"level": "h1", "text": "Security Direction"}],
  "http_status": 200,
  "content_length": 15420,
  "scraped_at": "2024-01-01T12:00:00"
}
```

## 🔧 Advanced Features

### **Link Enrichment Example**
**Original HTML in Directions:**
```html
<p>See our <a href="https://handbook.gitlab.com/security/">security handbook</a> for details.</p>
```

**Enriched Content:**
```
See our security handbook (Reference: The document 'security handbook' is available at https://handbook.gitlab.com/security/) for details.
```

### **Boundary Scoping**
The scraper intelligently filters URLs to only process:
- ✅ `https://about.gitlab.com/direction/...` (directions pages)
- ❌ `https://about.gitlab.com/blog/...` (blog posts)
- ❌ `https://handbook.gitlab.com/...` (already processed separately)

### **Configurable Settings**
Edit `config.py` to customize:
- **Request delays** for respectful crawling
- **Maximum crawling depth**
- **Output directories**
- **URL filtering patterns**

## 📝 Command Line Options

```bash
# Basic usage
python scraper.py                    # Process both sources
python scraper.py --handbook-only    # Handbook markdown only
python scraper.py --directions-only  # Directions web scraping only

# Control options
python scraper.py --max-pages 50     # Limit directions pages
python scraper.py --resume          # Resume from existing data

# Skip options
python scraper.py --skip-handbook   # Skip handbook processing
python scraper.py --skip-directions # Skip directions scraping
```

## 🎯 For RAG Applications

### **Why This Format is Ideal**
1. **Structured Data**: Consistent JSON format across all sources
2. **Rich Metadata**: Source types, timestamps, file paths for filtering
3. **Content Quality**: Cleaned text with preserved structure
4. **Cross-References**: Explicit links between directions and handbook
5. **Source Separation**: Can query specific content types

### **RAG Integration Strategy**
```python
# Example: Query-specific source filtering
def get_relevant_content(query, source_type=None):
    if source_type == "handbook":
        # Search handbook data for detailed documentation
        return search_handbook_data(query)
    elif source_type == "directions":
        # Search directions for strategic information
        return search_directions_data(query)
    else:
        # Search both with enriched cross-references
        return search_combined_data(query)
```

## 📈 Performance & Scale

### **Current Results**
- **Handbook**: 4,751 pages (632MB) in ~4 minutes
- **Directions**: Variable based on GitLab content
- **Processing Speed**: ~19 files/second for markdown
- **Average Content**: 114,285 characters per handbook page

### **Optimization Features**
- **Rate Limiting**: Configurable delays between requests
- **Streaming Processing**: Memory-efficient for large datasets
- **Periodic Saves**: Data saved every 50-100 pages
- **Resume Capability**: Restart from interruptions

## 🛠 Troubleshooting

### **Common Issues**
1. **SSL Errors**: The scraper handles SSL verification issues automatically
2. **Rate Limiting**: Adjust `REQUEST_DELAY` in config.py if needed
3. **Memory Issues**: Process in smaller batches with `--max-pages`
4. **Network Timeouts**: Increase `REQUEST_TIMEOUT` in config.py

### **Debugging**
```bash
# Check logs
tail -f scraper.log

# Inspect data
python data_info.py

# Test specific components
python test_boundary_scoping.py
```

## 🔍 System Architecture

### **Core Components**
1. **GitCloner**: Manages Git repository operations
2. **MarkdownParser**: Processes handbook markdown files
3. **WebClient**: Handles HTTP requests with rate limiting
4. **ContentExtractor**: Parses HTML and enriches links
5. **URLCrawler**: Manages URL discovery with boundary scoping
6. **DataStorage**: Handles JSON output and deduplication

### **Data Flow**
```
Handbook: Git Repo → Markdown Parser → JSON Storage
Directions: Web Pages → Content Extractor → Link Enricher → JSON Storage
```

## 🎉 Benefits

### **For Development**
- **Modular Design**: Easy to extend and modify
- **Comprehensive Testing**: Multiple test suites
- **Clear Documentation**: Well-documented codebase
- **Error Recovery**: Robust error handling

### **For RAG Applications**
- **High-Quality Data**: Cleaned and enriched content
- **Flexible Querying**: Source-specific or combined searches
- **Rich Context**: Cross-references between documentation types
- **Structured Format**: Easy integration with vector databases

## 📞 Support

This scraper is designed to be self-contained and well-documented. Key files for understanding:

- **Configuration**: `config.py`
- **Main Logic**: `scraper.py`
- **Testing**: `test_*.py` files
- **Data Inspection**: `data_info.py`

For issues or customization, check the modular components in their respective files.

---

**Ready to collect GitLab documentation for your RAG application!** 🚀