#!/usr/bin/env python3
"""
Enhanced AI Research Crawler with Automatic Summarization
"""

import logging
from pathlib import Path
from ai_research_crawler import AIResearchCrawler, PaperMetadata
from pdf_extractor import PDFTextExtractor
from paper_summarizer import PaperSummarizer
import config

logger = logging.getLogger(__name__)


class EnhancedAIResearchCrawler(AIResearchCrawler):
    """AI Research Crawler with automatic summarization"""

    def __init__(self, output_dir: str = "ai_papers",
                 semantic_scholar_api_key: str = None,
                 openai_api_key: str = None,
                 summarize: bool = True):
        """
        Initialize enhanced crawler with summarization

        Args:
            output_dir: Directory to save papers
            semantic_scholar_api_key: Semantic Scholar API key
            openai_api_key: OpenAI API key for summarization
            summarize: Enable automatic summarization
        """
        super().__init__(output_dir, semantic_scholar_api_key)

        self.summarize_enabled = summarize and openai_api_key

        if self.summarize_enabled:
            self.pdf_extractor = PDFTextExtractor(max_pages=50)  # 50 sayfa için
            self.summarizer = PaperSummarizer(api_key=openai_api_key)
            logger.info("✓ Summarization enabled (Detaylı mod: 50 sayfa, 12K token)")
        else:
            logger.info("✗ Summarization disabled (no API key)")

        # Create summaries directory
        self.summaries_dir = self.output_dir / "summaries"
        self.summaries_dir.mkdir(exist_ok=True)

    def search_and_download(self, query: str, max_results_per_source: int = 50,
                          sources: list = None):
        """
        Search, download, and summarize papers

        Args:
            query: Search query
            max_results_per_source: Maximum papers per source
            sources: Sources to search
        """
        if sources is None:
            sources = ['arxiv', 'semantic_scholar']

        logger.info(f"Starting enhanced search for: '{query}'")
        logger.info(f"Summarization: {'Enabled' if self.summarize_enabled else 'Disabled'}")

        all_papers = []

        # Search arXiv
        if 'arxiv' in sources:
            try:
                arxiv_papers = self.arxiv_crawler.search(
                    query,
                    max_results=max_results_per_source,
                    category='cs.AI'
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

        # Download and summarize PDFs
        for i, paper in enumerate(all_papers, 1):
            logger.info(f"Processing paper {i}/{len(all_papers)}")

            # Download PDF
            from urllib.parse import urlparse
            domain = urlparse(paper.pdf_url).netloc
            self.rate_limiter.wait_if_needed(domain)

            pdf_path = self.pdf_downloader.download_pdf(paper, self.session)

            if pdf_path:
                self.stats['papers_downloaded'] += 1

                # Summarize if enabled
                if self.summarize_enabled:
                    self._summarize_paper(pdf_path, paper)

            elif pdf_path is None:
                self.stats['duplicates_skipped'] += 1
            else:
                self.stats['errors'] += 1

        # Print summary
        self._print_summary()

    def _summarize_paper(self, pdf_path: Path, metadata: PaperMetadata):
        """
        Create summary for a downloaded paper

        Args:
            pdf_path: Path to PDF file
            metadata: Paper metadata
        """
        try:
            logger.info(f"Creating summary for: {pdf_path.name}")

            # Extract text from PDF
            text = self.pdf_extractor.extract_text(pdf_path)

            if not text:
                logger.warning(f"Could not extract text from {pdf_path.name}")
                return

            # Estimate cost
            cost_info = self.summarizer.estimate_cost(text)
            logger.info(
                f"Estimated cost: ${cost_info['estimated_cost_usd']:.6f} "
                f"({cost_info['input_tokens']} input tokens)"
            )

            # Create metadata dict
            meta_dict = {
                'title': metadata.title,
                'authors': metadata.authors,
                'year': metadata.year,
                'source': metadata.source
            }

            # Generate summary
            summary = self.summarizer.summarize_paper(text, meta_dict)

            if summary:
                # Save summary
                summary_filename = pdf_path.stem + "_OZET.md"
                summary_path = self.summaries_dir / summary_filename

                self.summarizer.save_summary(summary, summary_path)

                logger.info(f"✓ Summary saved: {summary_filename}")

                # Also save metadata
                self._save_paper_info(pdf_path, metadata, summary_path)

        except Exception as e:
            logger.error(f"Error summarizing {pdf_path.name}: {e}")

    def _save_paper_info(self, pdf_path: Path, metadata: PaperMetadata,
                        summary_path: Path):
        """Save paper information file"""
        try:
            info_path = self.summaries_dir / (pdf_path.stem + "_INFO.txt")

            with open(info_path, 'w', encoding='utf-8') as f:
                f.write(f"Başlık: {metadata.title}\n")
                f.write(f"Yazarlar: {', '.join(metadata.authors)}\n")
                f.write(f"Yıl: {metadata.year}\n")
                f.write(f"Kaynak: {metadata.source}\n")
                f.write(f"PDF URL: {metadata.pdf_url}\n")
                f.write(f"PDF Dosyası: {pdf_path.name}\n")
                f.write(f"Özet Dosyası: {summary_path.name}\n")

                if metadata.doi:
                    f.write(f"DOI: {metadata.doi}\n")
                if metadata.arxiv_id:
                    f.write(f"arXiv ID: {metadata.arxiv_id}\n")

                f.write(f"\nÖzet: {metadata.abstract[:500]}...\n")

        except Exception as e:
            logger.error(f"Error saving paper info: {e}")

    def summarize_existing_pdf(self, pdf_path: str):
        """
        Summarize an existing PDF file

        Args:
            pdf_path: Path to PDF file
        """
        if not self.summarize_enabled:
            logger.error("Summarization not enabled (no API key)")
            return None

        pdf_file = Path(pdf_path)

        if not pdf_file.exists():
            logger.error(f"PDF file not found: {pdf_path}")
            return None

        # Extract text
        text = self.pdf_extractor.extract_text(pdf_file)

        if not text:
            logger.error("Could not extract text from PDF")
            return None

        # Create summary
        summary = self.summarizer.summarize_paper(text)

        if summary:
            # Save summary
            summary_filename = pdf_file.stem + "_OZET.md"
            summary_path = self.summaries_dir / summary_filename

            self.summarizer.save_summary(summary, summary_path)

            logger.info(f"✓ Summary saved: {summary_path}")
            return summary_path

        return None


# Example usage
if __name__ == "__main__":
    # Initialize enhanced crawler
    crawler = EnhancedAIResearchCrawler(
        output_dir="ai_papers",
        openai_api_key=config.OPENAI_API_KEY,
        summarize=True
    )

    # Search and download with automatic summarization
    crawler.search_and_download(
        query="transformer models",
        max_results_per_source=3,
        sources=['arxiv']
    )
