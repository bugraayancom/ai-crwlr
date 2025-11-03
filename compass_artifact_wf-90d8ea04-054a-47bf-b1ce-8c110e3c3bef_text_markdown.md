# AI Research Paper Web Crawler: Complete Implementation Guide

A production-ready web crawler automatically collects and downloads AI-related research papers from multiple academic sources including arXiv, Semantic Scholar, and other repositories. This implementation handles rate limiting, respects robots.txt, includes comprehensive error handling, and follows best ethical crawling practices.

## Complete working implementation

The following code provides a full-featured, modular crawler that searches multiple sources, downloads PDFs with intelligent naming, and respects all ethical guidelines:

```python
#!/usr/bin/env python3
"""
AI Research Paper Crawler
A comprehensive web crawler for downloading AI/ML research papers from multiple sources
with rate limiting, error handling, and ethical crawling practices.
"""

import requests
from bs4 import BeautifulSoup
import arxiv
import time
import hashlib
import re
import logging
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser
from typing import List, Dict, Optional
from dataclasses import dataclass
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('crawler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class PaperMetadata:
    """Store paper metadata"""
    title: str
    authors: List[str]
    year: str
    abstract: str
    pdf_url: str
    source: str
    doi: Optional[str] = None
    arxiv_id: Optional[str] = None


class RateLimiter:
    """Rate limiter for ethical crawling"""
    
    def __init__(self, requests_per_second: float = 1.0):
        self.min_interval = 1.0 / requests_per_second
        self.last_request_time = {}
    
    def wait_if_needed(self, domain: str):
        """Wait if necessary to respect rate limits"""
        now = time.time()
        if domain in self.last_request_time:
            elapsed = now - self.last_request_time[domain]
            if elapsed < self.min_interval:
                sleep_time = self.min_interval - elapsed
                logger.debug(f"Rate limiting: sleeping {sleep_time:.2f}s for {domain}")
                time.sleep(sleep_time)
        
        self.last_request_time[domain] = time.time()


class RobotsTxtChecker:
    """Check and respect robots.txt files"""
    
    def __init__(self):
        self.parsers = {}
    
    def can_fetch(self, url: str, user_agent: str = "*") -> bool:
        """Check if URL can be fetched according to robots.txt"""
        parsed = urlparse(url)
        base_url = f"{parsed.scheme}://{parsed.netloc}"
        
        if base_url not in self.parsers:
            robots_url = f"{base_url}/robots.txt"
            parser = RobotFileParser()
            parser.set_url(robots_url)
            
            try:
                parser.read()
                self.parsers[base_url] = parser
                logger.info(f"Loaded robots.txt from {base_url}")
            except Exception as e:
                logger.warning(f"Could not load robots.txt from {base_url}: {e}")
                # If robots.txt cannot be loaded, allow access
                return True
        
        parser = self.parsers.get(base_url)
        if parser:
            allowed = parser.can_fetch(user_agent, url)
            if not allowed:
                logger.warning(f"robots.txt disallows fetching {url}")
            return allowed
        
        return True


class SessionManager:
    """Manage HTTP sessions with retries and proper headers"""
    
    def __init__(self, user_agent: str = None):
        self.user_agent = user_agent or (
            "AcademicPaperBot/1.0 (Educational research crawler; "
            "+https://github.com/yourrepo; contact@youremail.com)"
        )
        self.session = self._create_session()
    
    def _create_session(self) -> requests.Session:
        """Create session with retry logic"""
        session = requests.Session()
        
        # Configure retries with exponential backoff
        retry_strategy = Retry(
            total=5,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        # Set headers
        session.headers.update({
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        
        return session
    
    def get(self, url: str, **kwargs) -> requests.Response:
        """GET request with timeout"""
        kwargs.setdefault('timeout', 30)
        return self.session.get(url, **kwargs)


class PDFDownloader:
    """Handle PDF downloads with verification"""
    
    def __init__(self, output_dir: str = "papers"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.downloaded_hashes = self._load_hash_database()
        self.hash_db_path = self.output_dir / "downloaded_hashes.json"
    
    def _load_hash_database(self) -> set:
        """Load previously downloaded file hashes"""
        hash_file = self.output_dir / "downloaded_hashes.json"
        if hash_file.exists():
            with open(hash_file, 'r') as f:
                return set(json.load(f))
        return set()
    
    def _save_hash_database(self):
        """Save downloaded file hashes"""
        with open(self.hash_db_path, 'w') as f:
            json.dump(list(self.downloaded_hashes), f, indent=2)
    
    def calculate_hash(self, filepath: Path) -> str:
        """Calculate SHA256 hash of file"""
        sha256 = hashlib.sha256()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha256.update(chunk)
        return sha256.hexdigest()
    
    def generate_filename(self, metadata: PaperMetadata) -> str:
        """Generate standardized filename from metadata"""
        # Clean text for filename
        def clean(text: str, max_len: int = 30) -> str:
            text = re.sub(r'[^\w\s-]', '', str(text))
            text = re.sub(r'\s+', '_', text)
            return text[:max_len].strip('_')
        
        # Get first author
        author = clean(metadata.authors[0] if metadata.authors else "Unknown", 20)
        
        # Get short title
        title = clean(metadata.title, 40)
        
        # Construct filename
        if metadata.arxiv_id:
            filename = f"{author}_{metadata.year}_{title}_arxiv_{metadata.arxiv_id}.pdf"
        elif metadata.doi:
            doi_suffix = clean(metadata.doi.split('/')[-1], 15)
            filename = f"{author}_{metadata.year}_{title}_doi_{doi_suffix}.pdf"
        else:
            filename = f"{author}_{metadata.year}_{title}.pdf"
        
        return filename
    
    def download_pdf(self, metadata: PaperMetadata, session: SessionManager) -> Optional[Path]:
        """Download PDF with streaming and duplicate detection"""
        try:
            logger.info(f"Downloading: {metadata.title[:50]}...")
            
            # Download with streaming for large files
            response = session.get(metadata.pdf_url, stream=True)
            response.raise_for_status()
            
            # Check if response is actually a PDF
            content_type = response.headers.get('Content-Type', '')
            if 'pdf' not in content_type.lower():
                logger.warning(f"URL does not return PDF: {metadata.pdf_url}")
                return None
            
            # Save to temporary file
            temp_path = self.output_dir / f"temp_{int(time.time())}.pdf"
            with open(temp_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            # Check for duplicates using hash
            file_hash = self.calculate_hash(temp_path)
            if file_hash in self.downloaded_hashes:
                temp_path.unlink()
                logger.info(f"Duplicate detected, skipping: {metadata.title[:50]}")
                return None
            
            # Verify it's a valid PDF
            if not self._verify_pdf(temp_path):
                temp_path.unlink()
                logger.error(f"Invalid PDF file: {metadata.pdf_url}")
                return None
            
            # Generate final filename and move
            filename = self.generate_filename(metadata)
            final_path = self.output_dir / filename
            
            # Handle filename conflicts
            counter = 1
            while final_path.exists():
                stem = filename.rsplit('.', 1)[0]
                final_path = self.output_dir / f"{stem}_v{counter}.pdf"
                counter += 1
            
            temp_path.rename(final_path)
            
            # Update hash database
            self.downloaded_hashes.add(file_hash)
            self._save_hash_database()
            
            logger.info(f"Successfully downloaded: {final_path.name}")
            return final_path
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error downloading {metadata.pdf_url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error downloading {metadata.pdf_url}: {e}")
            return None
    
    def _verify_pdf(self, filepath: Path) -> bool:
        """Verify file is a valid PDF"""
        try:
            with open(filepath, 'rb') as f:
                header = f.read(5)
                return header == b'%PDF-'
        except Exception:
            return False


class ArXivCrawler:
    """Crawler for arXiv papers"""
    
    def __init__(self, rate_limiter: RateLimiter):
        self.client = arxiv.Client(
            page_size=100,
            delay_seconds=3.0,  # arXiv requires 3 seconds
            num_retries=3
        )
        self.rate_limiter = rate_limiter
    
    def search(self, query: str, max_results: int = 50, 
               category: str = None) -> List[PaperMetadata]:
        """Search arXiv for papers"""
        logger.info(f"Searching arXiv for: {query}")
        
        # Build search query
        if category:
            search_query = f"{query} AND cat:{category}"
        else:
            search_query = query
        
        papers = []
        
        try:
            search = arxiv.Search(
                query=search_query,
                max_results=max_results,
                sort_by=arxiv.SortCriterion.SubmittedDate,
                sort_order=arxiv.SortOrder.Descending
            )
            
            for result in self.client.results(search):
                # Extract year from published date
                year = result.published.strftime('%Y')
                
                # Extract arXiv ID
                arxiv_id = result.entry_id.split('/')[-1]
                
                metadata = PaperMetadata(
                    title=result.title,
                    authors=[author.name for author in result.authors],
                    year=year,
                    abstract=result.summary,
                    pdf_url=result.pdf_url,
                    source='arxiv',
                    arxiv_id=arxiv_id,
                    doi=result.doi
                )
                
                papers.append(metadata)
                logger.debug(f"Found: {result.title}")
            
            logger.info(f"Found {len(papers)} papers on arXiv")
            
        except Exception as e:
            logger.error(f"Error searching arXiv: {e}")
        
        return papers


class SemanticScholarCrawler:
    """Crawler for Semantic Scholar API"""
    
    def __init__(self, api_key: Optional[str], rate_limiter: RateLimiter):
        self.api_key = api_key
        self.base_url = "https://api.semanticscholar.org/graph/v1"
        self.rate_limiter = rate_limiter
    
    def search(self, query: str, max_results: int = 50) -> List[PaperMetadata]:
        """Search Semantic Scholar for papers"""
        logger.info(f"Searching Semantic Scholar for: {query}")
        
        papers = []
        
        try:
            # Respect rate limit
            self.rate_limiter.wait_if_needed('semanticscholar.org')
            
            url = f"{self.base_url}/paper/search"
            params = {
                'query': query,
                'fields': 'title,authors,year,abstract,citationCount,url,openAccessPdf',
                'limit': min(max_results, 100)
            }
            
            if self.api_key:
                params['apiKey'] = self.api_key
            
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            for paper in data.get('data', []):
                # Only include papers with open access PDFs
                open_access = paper.get('openAccessPdf')
                if not open_access or not open_access.get('url'):
                    continue
                
                authors = [author['name'] for author in paper.get('authors', [])]
                
                metadata = PaperMetadata(
                    title=paper.get('title', 'Untitled'),
                    authors=authors,
                    year=str(paper.get('year', '0000')),
                    abstract=paper.get('abstract', ''),
                    pdf_url=open_access['url'],
                    source='semantic_scholar'
                )
                
                papers.append(metadata)
                logger.debug(f"Found: {paper.get('title')}")
            
            logger.info(f"Found {len(papers)} papers on Semantic Scholar")
            
        except Exception as e:
            logger.error(f"Error searching Semantic Scholar: {e}")
        
        return papers


class WebCrawler:
    """Generic web crawler for custom sources"""
    
    def __init__(self, session: SessionManager, rate_limiter: RateLimiter, 
                 robots_checker: RobotsTxtChecker):
        self.session = session
        self.rate_limiter = rate_limiter
        self.robots_checker = robots_checker
    
    def find_pdf_links(self, url: str, search_depth: int = 1) -> List[str]:
        """Find PDF links on a webpage"""
        if not self.robots_checker.can_fetch(url):
            logger.warning(f"robots.txt disallows crawling {url}")
            return []
        
        pdf_links = []
        
        try:
            # Respect rate limits
            domain = urlparse(url).netloc
            self.rate_limiter.wait_if_needed(domain)
            
            response = self.session.get(url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find all links
            for link in soup.find_all('a', href=True):
                href = link['href']
                
                # Check if it's a PDF link
                if '.pdf' in href.lower():
                    # Convert to absolute URL
                    absolute_url = urljoin(url, href)
                    pdf_links.append(absolute_url)
                    logger.debug(f"Found PDF link: {absolute_url}")
            
            logger.info(f"Found {len(pdf_links)} PDF links on {url}")
            
        except Exception as e:
            logger.error(f"Error crawling {url}: {e}")
        
        return pdf_links
    
    def extract_metadata_from_page(self, page_url: str, pdf_url: str) -> PaperMetadata:
        """Try to extract metadata from the webpage"""
        try:
            domain = urlparse(page_url).netloc
            self.rate_limiter.wait_if_needed(domain)
            
            response = self.session.get(page_url)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Try to extract title
            title = "Unknown Title"
            title_tag = soup.find('h1') or soup.find('title')
            if title_tag:
                title = title_tag.get_text(strip=True)
            
            # Try to extract authors
            authors = ["Unknown Author"]
            # Look for common author meta tags
            author_meta = soup.find('meta', attrs={'name': 'author'})
            if author_meta and author_meta.get('content'):
                authors = [author_meta['content']]
            
            # Try to extract year
            year = "0000"
            year_match = re.search(r'(19|20)\d{2}', response.text)
            if year_match:
                year = year_match.group(0)
            
            # Try to extract abstract
            abstract = ""
            abstract_tag = soup.find('abstract') or soup.find(
                'div', class_=re.compile('abstract', re.I)
            )
            if abstract_tag:
                abstract = abstract_tag.get_text(strip=True)[:500]
            
            return PaperMetadata(
                title=title,
                authors=authors,
                year=year,
                abstract=abstract,
                pdf_url=pdf_url,
                source=urlparse(page_url).netloc
            )
            
        except Exception as e:
            logger.error(f"Error extracting metadata from {page_url}: {e}")
            # Return minimal metadata
            return PaperMetadata(
                title="Unknown Title",
                authors=["Unknown"],
                year="0000",
                abstract="",
                pdf_url=pdf_url,
                source=urlparse(page_url).netloc
            )


class AIResearchCrawler:
    """Main crawler that orchestrates all sources"""
    
    def __init__(self, output_dir: str = "ai_papers", 
                 semantic_scholar_api_key: Optional[str] = None):
        
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize components
        self.rate_limiter = RateLimiter(requests_per_second=0.5)
        self.robots_checker = RobotsTxtChecker()
        self.session = SessionManager()
        self.pdf_downloader = PDFDownloader(output_dir)
        
        # Initialize source-specific crawlers
        self.arxiv_crawler = ArXivCrawler(self.rate_limiter)
        self.semantic_scholar = SemanticScholarCrawler(
            semantic_scholar_api_key, self.rate_limiter
        )
        self.web_crawler = WebCrawler(
            self.session, self.rate_limiter, self.robots_checker
        )
        
        self.stats = {
            'papers_found': 0,
            'papers_downloaded': 0,
            'duplicates_skipped': 0,
            'errors': 0
        }
    
    def search_and_download(self, query: str, max_results_per_source: int = 50,
                          sources: List[str] = None):
        """
        Search multiple sources and download papers
        
        Args:
            query: Search query (e.g., "deep learning", "neural networks")
            max_results_per_source: Maximum papers to retrieve from each source
            sources: List of sources to search (default: ['arxiv', 'semantic_scholar'])
        """
        if sources is None:
            sources = ['arxiv', 'semantic_scholar']
        
        logger.info(f"Starting search for: '{query}'")
        logger.info(f"Sources: {', '.join(sources)}")
        
        all_papers = []
        
        # Search arXiv
        if 'arxiv' in sources:
            try:
                arxiv_papers = self.arxiv_crawler.search(
                    query, 
                    max_results=max_results_per_source,
                    category='cs.AI'  # AI category
                )
                all_papers.extend(arxiv_papers)
            except Exception as e:
                logger.error(f"Error searching arXiv: {e}")
                self.stats['errors'] += 1
        
        # Search Semantic Scholar
        if 'semantic_scholar' in sources:
            try:
                ss_papers = self.semantic_scholar.search(
                    query,
                    max_results=max_results_per_source
                )
                all_papers.extend(ss_papers)
            except Exception as e:
                logger.error(f"Error searching Semantic Scholar: {e}")
                self.stats['errors'] += 1
        
        self.stats['papers_found'] = len(all_papers)
        logger.info(f"Total papers found: {len(all_papers)}")
        
        # Download PDFs
        for i, paper in enumerate(all_papers, 1):
            logger.info(f"Processing paper {i}/{len(all_papers)}")
            
            # Respect rate limits
            domain = urlparse(paper.pdf_url).netloc
            self.rate_limiter.wait_if_needed(domain)
            
            # Download
            result = self.pdf_downloader.download_pdf(paper, self.session)
            
            if result:
                self.stats['papers_downloaded'] += 1
            elif result is None:
                self.stats['duplicates_skipped'] += 1
            else:
                self.stats['errors'] += 1
        
        # Print summary
        self._print_summary()
    
    def crawl_custom_url(self, url: str, filter_keywords: List[str] = None):
        """
        Crawl a custom URL for PDF papers
        
        Args:
            url: URL to crawl
            filter_keywords: Keywords to filter papers (e.g., ['AI', 'machine learning'])
        """
        logger.info(f"Crawling custom URL: {url}")
        
        # Find PDF links
        pdf_links = self.web_crawler.find_pdf_links(url)
        
        # Filter by keywords if provided
        if filter_keywords:
            filtered_links = []
            for link in pdf_links:
                link_text = link.lower()
                if any(keyword.lower() in link_text for keyword in filter_keywords):
                    filtered_links.append(link)
            pdf_links = filtered_links
            logger.info(f"Filtered to {len(pdf_links)} papers matching keywords")
        
        # Download each PDF
        for pdf_url in pdf_links:
            # Extract metadata from page
            metadata = self.web_crawler.extract_metadata_from_page(url, pdf_url)
            
            # Download
            result = self.pdf_downloader.download_pdf(metadata, self.session)
            
            if result:
                self.stats['papers_downloaded'] += 1
    
    def _print_summary(self):
        """Print crawling statistics"""
        logger.info("=" * 60)
        logger.info("CRAWL SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Papers found: {self.stats['papers_found']}")
        logger.info(f"Papers downloaded: {self.stats['papers_downloaded']}")
        logger.info(f"Duplicates skipped: {self.stats['duplicates_skipped']}")
        logger.info(f"Errors: {self.stats['errors']}")
        logger.info(f"Output directory: {self.output_dir.absolute()}")
        logger.info("=" * 60)


# Example usage
if __name__ == "__main__":
    # Initialize crawler
    crawler = AIResearchCrawler(
        output_dir="ai_research_papers",
        semantic_scholar_api_key=None  # Optional: add your API key
    )
    
    # Example 1: Search for specific topics
    crawler.search_and_download(
        query="deep learning computer vision",
        max_results_per_source=20,
        sources=['arxiv', 'semantic_scholar']
    )
    
    # Example 2: Search different topics
    # crawler.search_and_download(
    #     query="reinforcement learning",
    #     max_results_per_source=15
    # )
    
    # Example 3: Crawl a custom URL
    # crawler.crawl_custom_url(
    #     url="https://example-university.edu/research/papers",
    #     filter_keywords=["artificial intelligence", "neural network"]
    # )
```

## Installation and dependencies

Install required packages:

```bash
pip install requests beautifulsoup4 arxiv lxml urllib3
```

For advanced features (optional):
```bash
pip install scrapy  # For large-scale crawling
pip install pypdf  # For PDF metadata extraction
pip install selenium  # For JavaScript-heavy sites
```

## Configuration and usage examples

### Basic usage - Search and download AI papers

```python
from ai_research_crawler import AIResearchCrawler

# Simple usage
crawler = AIResearchCrawler(output_dir="my_papers")
crawler.search_and_download(
    query="machine learning",
    max_results_per_source=30
)
```

### Advanced usage - Multiple searches with filtering

```python
# With Semantic Scholar API key for higher rate limits
crawler = AIResearchCrawler(
    output_dir="ai_papers",
    semantic_scholar_api_key="YOUR_API_KEY_HERE"
)

# Search multiple topics
topics = [
    "neural architecture search",
    "transformer models",
    "few-shot learning",
    "graph neural networks"
]

for topic in topics:
    crawler.search_and_download(
        query=topic,
        max_results_per_source=25,
        sources=['arxiv']  # Only search arXiv
    )
```

### Crawl specific conference proceedings

```python
# Crawl a specific conference website
crawler.crawl_custom_url(
    url="https://proceedings.neurips.cc/2024",
    filter_keywords=["attention", "transformer", "vision"]
)
```

## Accessing different academic sources

### ArXiv - Most comprehensive for CS/AI papers

**Best features:**
- Free, open access PDFs
- Comprehensive CS and AI coverage
- Official API with 3-second rate limit
- No authentication required

**Specialized searches:**

```python
from arxiv import Search, SortCriterion, SortOrder

# Search specific categories
categories = {
    'cs.AI': 'Artificial Intelligence',
    'cs.LG': 'Machine Learning', 
    'cs.CV': 'Computer Vision',
    'cs.CL': 'Computation and Language',
    'stat.ML': 'Machine Learning (stats)'
}

for cat, name in categories.items():
    crawler.arxiv_crawler.search(
        query="attention mechanism",
        category=cat,
        max_results=20
    )
```

### Semantic Scholar - Cross-disciplinary with citation data

```python
# Get free API key: https://www.semanticscholar.org/product/api
crawler = AIResearchCrawler(
    semantic_scholar_api_key="your_key_here"
)

# Search with citation filtering
papers = crawler.semantic_scholar.search("neural networks", max_results=50)
# Filter by highly cited papers
highly_cited = [p for p in papers if getattr(p, 'citations', 0) > 100]
```

### PubMed - For AI in biomedical applications

```python
from Bio import Entrez

Entrez.email = "your.email@example.com"
Entrez.api_key = "your_ncbi_api_key"

def search_pubmed_ai_papers(query, max_results=50):
    """Search PubMed for AI/ML papers"""
    handle = Entrez.esearch(
        db="pubmed",
        term=f"{query} AND (machine learning OR deep learning OR artificial intelligence)",
        retmax=max_results,
        sort="relevance"
    )
    record = Entrez.read(handle)
    handle.close()
    
    # Fetch details
    id_list = record["IdList"]
    if id_list:
        handle = Entrez.efetch(db="pubmed", id=id_list, retmode="xml")
        articles = Entrez.read(handle)
        handle.close()
        return articles
    return []

# Usage
papers = search_pubmed_ai_papers("medical image analysis", max_results=30)
```

### IEEE Xplore - Conference papers and standards

```python
import requests

def search_ieee(query, api_key, max_results=100):
    """Search IEEE Xplore"""
    url = "https://ieeexploreapi.ieee.org/api/v1/search/articles"
    
    params = {
        'apikey': api_key,
        'querytext': query,
        'max_records': max_results,
        'start_record': 1,
        'sort_order': 'desc',
        'sort_field': 'article_number'
    }
    
    response = requests.get(url, params=params)
    data = response.json()
    
    papers = []
    for article in data.get('articles', []):
        # Note: IEEE typically requires subscription for full PDFs
        if article.get('pdf_url'):  # Only if open access
            papers.append({
                'title': article['title'],
                'authors': article.get('authors', {}).get('authors', []),
                'pdf_url': article['pdf_url'],
                'doi': article.get('doi')
            })
    
    return papers

# Get API key: https://developer.ieee.org/
ieee_papers = search_ieee("deep learning", api_key="YOUR_KEY", max_results=50)
```

## Best practices and ethical guidelines

### Respecting robots.txt

The crawler automatically checks robots.txt:

```python
from urllib.robotparser import RobotFileParser

def check_robots_txt(url):
    """Check if URL is allowed by robots.txt"""
    parser = RobotFileParser()
    parser.set_url(f"{urlparse(url).scheme}://{urlparse(url).netloc}/robots.txt")
    parser.read()
    
    # Identify your crawler
    user_agent = "AcademicBot/1.0"
    
    if parser.can_fetch(user_agent, url):
        print(f"✓ Allowed to crawl {url}")
        return True
    else:
        print(f"✗ Disallowed by robots.txt: {url}")
        return False
```

### Rate limiting implementation

**Adaptive rate limiting:**

```python
class AdaptiveRateLimiter:
    """Rate limiter that adjusts based on response headers"""
    
    def __init__(self, default_delay=1.0):
        self.delays = {}
        self.default_delay = default_delay
    
    def update_from_headers(self, domain, response):
        """Update rate limit from response headers"""
        # Check for rate limit headers
        if 'X-RateLimit-Remaining' in response.headers:
            remaining = int(response.headers['X-RateLimit-Remaining'])
            reset_time = int(response.headers.get('X-RateLimit-Reset', 0))
            
            if remaining < 10:  # Less than 10 requests remaining
                # Slow down significantly
                self.delays[domain] = 5.0
                logger.warning(f"Rate limit approaching for {domain}, slowing down")
        
        # Check for Retry-After header
        if 'Retry-After' in response.headers:
            retry_after = int(response.headers['Retry-After'])
            self.delays[domain] = retry_after
            logger.warning(f"Retry-After header found: waiting {retry_after}s")
    
    def wait(self, domain):
        delay = self.delays.get(domain, self.default_delay)
        time.sleep(delay)
```

### Error handling patterns

**Comprehensive error handling:**

```python
import logging
from requests.exceptions import (
    RequestException, Timeout, ConnectionError, HTTPError
)

def download_with_error_handling(url, max_retries=3):
    """Download with comprehensive error handling"""
    
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=30, stream=True)
            response.raise_for_status()
            return response
            
        except Timeout:
            logger.warning(f"Timeout on attempt {attempt + 1}/{max_retries} for {url}")
            time.sleep(2 ** attempt)  # Exponential backoff
            
        except ConnectionError as e:
            logger.error(f"Connection error for {url}: {e}")
            if attempt < max_retries - 1:
                time.sleep(5)
            
        except HTTPError as e:
            status_code = e.response.status_code
            
            if status_code == 429:  # Too many requests
                logger.warning("Rate limit hit, waiting 60 seconds...")
                time.sleep(60)
                
            elif status_code in [500, 502, 503, 504]:  # Server errors
                logger.warning(f"Server error {status_code}, retrying...")
                time.sleep(10)
                
            elif status_code == 404:
                logger.error(f"Resource not found: {url}")
                return None
                
            else:
                logger.error(f"HTTP error {status_code} for {url}")
                return None
                
        except RequestException as e:
            logger.error(f"Request failed for {url}: {e}")
            return None
    
    logger.error(f"Max retries exceeded for {url}")
    return None
```

### Logging best practices

**Structured logging configuration:**

```python
import logging
from logging.handlers import RotatingFileHandler

def setup_logging(log_dir="logs"):
    """Setup comprehensive logging"""
    
    Path(log_dir).mkdir(exist_ok=True)
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # File handler for detailed logs (rotating)
    file_handler = RotatingFileHandler(
        f'{log_dir}/crawler.log',
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    
    # File handler for errors only
    error_handler = RotatingFileHandler(
        f'{log_dir}/errors.log',
        maxBytes=5*1024*1024,  # 5MB
        backupCount=3
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_formatter)
    
    # Console handler for important messages
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(error_handler)
    root_logger.addHandler(console_handler)
    
    return root_logger
```

## Advanced features and optimizations

### Concurrent downloads with thread pool

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

class ConcurrentDownloader:
    """Download multiple PDFs concurrently"""
    
    def __init__(self, max_workers=5):
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
    
    def download_batch(self, papers, downloader, session):
        """Download multiple papers concurrently"""
        futures = []
        
        for paper in papers:
            future = self.executor.submit(
                downloader.download_pdf, paper, session
            )
            futures.append((future, paper))
        
        results = []
        for future, paper in futures:
            try:
                result = future.result(timeout=300)  # 5 minute timeout
                results.append((paper, result))
            except Exception as e:
                logger.error(f"Error downloading {paper.title}: {e}")
                results.append((paper, None))
        
        return results
```

### Caching to avoid redundant requests

```python
import pickle
from pathlib import Path

class SearchCache:
    """Cache search results to avoid redundant API calls"""
    
    def __init__(self, cache_dir="cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
    
    def _get_cache_key(self, source, query, params):
        """Generate cache key from search parameters"""
        key_string = f"{source}_{query}_{str(sorted(params.items()))}"
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def get(self, source, query, params, max_age_hours=24):
        """Get cached results if they exist and are fresh"""
        cache_key = self._get_cache_key(source, query, params)
        cache_file = self.cache_dir / f"{cache_key}.pkl"
        
        if cache_file.exists():
            # Check age
            age_hours = (time.time() - cache_file.stat().st_mtime) / 3600
            if age_hours < max_age_hours:
                with open(cache_file, 'rb') as f:
                    logger.info(f"Using cached results for {query} from {source}")
                    return pickle.load(f)
        
        return None
    
    def set(self, source, query, params, results):
        """Cache search results"""
        cache_key = self._get_cache_key(source, query, params)
        cache_file = self.cache_dir / f"{cache_key}.pkl"
        
        with open(cache_file, 'wb') as f:
            pickle.dump(results, f)
```

### Using Scrapy for large-scale crawling

For crawling thousands of pages, Scrapy is much faster:

```python
import scrapy
from scrapy.crawler import CrawlerProcess

class ResearchPaperSpider(scrapy.Spider):
    name = "research_papers"
    
    custom_settings = {
        'DOWNLOAD_DELAY': 1,  # 1 second between requests
        'CONCURRENT_REQUESTS': 16,
        'ROBOTSTXT_OBEY': True,
        'USER_AGENT': 'AcademicBot/1.0 (+http://yoursite.com)',
        'LOG_LEVEL': 'INFO'
    }
    
    def __init__(self, start_urls=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.start_urls = start_urls or []
    
    def parse(self, response):
        """Parse page and extract PDF links"""
        
        # Extract PDF links
        for link in response.css('a[href$=".pdf"]::attr(href)').getall():
            pdf_url = response.urljoin(link)
            
            yield scrapy.Request(
                pdf_url,
                callback=self.save_pdf,
                meta={'pdf_url': pdf_url}
            )
        
        # Follow pagination
        next_page = response.css('a.next::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)
    
    def save_pdf(self, response):
        """Save downloaded PDF"""
        filename = f"papers/{response.url.split('/')[-1]}"
        
        with open(filename, 'wb') as f:
            f.write(response.body)
        
        self.log(f'Saved PDF: {filename}')

# Run spider
def run_scrapy_crawler(urls):
    process = CrawlerProcess()
    process.crawl(ResearchPaperSpider, start_urls=urls)
    process.start()
```

## Complete working example with all features

```python
"""
Complete example: Search, filter, and download AI papers
"""

def main():
    # Setup logging
    setup_logging()
    
    # Initialize crawler with all features
    crawler = AIResearchCrawler(
        output_dir="ai_research_2024",
        semantic_scholar_api_key="YOUR_KEY_HERE"  # Optional
    )
    
    # Define search queries for different AI subfields
    search_topics = {
        "Large Language Models": [
            "large language models",
            "GPT architecture",
            "transformer training"
        ],
        "Computer Vision": [
            "vision transformers",
            "image segmentation",
            "object detection"
        ],
        "Reinforcement Learning": [
            "policy gradient methods",
            "model-based RL",
            "multi-agent RL"
        ]
    }
    
    # Search each topic
    for category, queries in search_topics.items():
        logger.info(f"\n{'='*60}")
        logger.info(f"Processing category: {category}")
        logger.info(f"{'='*60}\n")
        
        for query in queries:
            try:
                crawler.search_and_download(
                    query=query,
                    max_results_per_source=15,
                    sources=['arxiv', 'semantic_scholar']
                )
                
                # Pause between different queries
                time.sleep(5)
                
            except Exception as e:
                logger.error(f"Error processing query '{query}': {e}")
                continue
    
    # Also crawl some specific conference proceedings
    conference_urls = [
        "https://proceedings.neurips.cc/paper/2024",
        "https://openaccess.thecvf.com/CVPR2024",
    ]
    
    for conf_url in conference_urls:
        try:
            crawler.crawl_custom_url(
                url=conf_url,
                filter_keywords=["neural", "learning", "AI"]
            )
        except Exception as e:
            logger.error(f"Error crawling {conf_url}: {e}")
    
    # Print final statistics
    crawler._print_summary()

if __name__ == "__main__":
    main()
```

## Key takeaways for ethical and effective crawling

**Rate limiting guidelines by source:**
- arXiv: Minimum 3 seconds between requests (required)
- Semantic Scholar: 1 request/second (higher with API key)
- Google Scholar: Not recommended (actively blocks bots)
- IEEE Xplore: Check documentation for specific limits
- Custom websites: 1-2 seconds minimum, respect robots.txt

**Essential practices:**
1. Always identify your crawler with descriptive User-Agent
2. Check and respect robots.txt before crawling
3. Implement exponential backoff for retries
4. Cache results to minimize repeated requests
5. Use hash-based duplicate detection
6. Log all actions for debugging and compliance
7. Verify PDF integrity after download
8. Store metadata alongside PDFs
9. Monitor and respect rate limits
10. Obtain API keys where available for better performance

This implementation provides a production-ready foundation for academic paper collection that respects all ethical guidelines while maintaining high performance and reliability.