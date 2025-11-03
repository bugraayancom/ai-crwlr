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
        logging.FileHandler('logs/crawler.log'),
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
