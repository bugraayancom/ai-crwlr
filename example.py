#!/usr/bin/env python3
"""
Example usage of AI Research Crawler
Run this file to see different use cases
"""

from ai_research_crawler import AIResearchCrawler
import config
import time

def example_1_basic_search():
    """Example 1: Basic search and download"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Search")
    print("="*60 + "\n")

    crawler = AIResearchCrawler(
        output_dir=config.OUTPUT_DIR,
        semantic_scholar_api_key=config.SEMANTIC_SCHOLAR_API_KEY
    )

    crawler.search_and_download(
        query="deep learning",
        max_results_per_source=10,
        sources=['arxiv']
    )


def example_2_multiple_topics():
    """Example 2: Search multiple topics"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Multiple Topics")
    print("="*60 + "\n")

    crawler = AIResearchCrawler(
        output_dir=config.OUTPUT_DIR,
        semantic_scholar_api_key=config.SEMANTIC_SCHOLAR_API_KEY
    )

    topics = [
        "transformer models",
        "computer vision",
        "reinforcement learning"
    ]

    for topic in topics:
        print(f"\nSearching for: {topic}")
        crawler.search_and_download(
            query=topic,
            max_results_per_source=5,
            sources=['arxiv']
        )
        time.sleep(2)  # Brief pause between topics


def example_3_specific_category():
    """Example 3: Search specific arXiv category"""
    print("\n" + "="*60)
    print("EXAMPLE 3: Specific Category Search")
    print("="*60 + "\n")

    crawler = AIResearchCrawler(output_dir=config.OUTPUT_DIR)

    # Search only computer vision papers
    arxiv_papers = crawler.arxiv_crawler.search(
        query="attention mechanism",
        category='cs.CV',  # Computer Vision
        max_results=10
    )

    print(f"Found {len(arxiv_papers)} papers")

    # Download them
    for paper in arxiv_papers:
        result = crawler.pdf_downloader.download_pdf(paper, crawler.session)
        if result:
            crawler.stats['papers_downloaded'] += 1


def example_4_custom_url():
    """Example 4: Crawl custom URL (use with caution)"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Custom URL Crawl")
    print("="*60 + "\n")

    crawler = AIResearchCrawler(output_dir=config.OUTPUT_DIR)

    # Example: Crawl a university research page
    # Note: Replace with actual URL
    url = "https://example-university.edu/ai-research/papers"

    crawler.crawl_custom_url(
        url=url,
        filter_keywords=["neural network", "machine learning"]
    )


def example_5_batch_processing():
    """Example 5: Batch process from config"""
    print("\n" + "="*60)
    print("EXAMPLE 5: Batch Processing from Config")
    print("="*60 + "\n")

    crawler = AIResearchCrawler(
        output_dir=config.OUTPUT_DIR,
        semantic_scholar_api_key=config.SEMANTIC_SCHOLAR_API_KEY
    )

    for category, queries in config.SEARCH_TOPICS.items():
        print(f"\n{'='*60}")
        print(f"Category: {category}")
        print(f"{'='*60}\n")

        for query in queries:
            print(f"Searching: {query}")
            crawler.search_and_download(
                query=query,
                max_results_per_source=5,
                sources=['arxiv']
            )
            time.sleep(2)


def main():
    """Main function - run examples"""
    print("\n" + "="*60)
    print("AI RESEARCH CRAWLER - EXAMPLES")
    print("="*60)

    # Uncomment the example you want to run

    # Example 1: Basic search
    example_1_basic_search()

    # Example 2: Multiple topics
    # example_2_multiple_topics()

    # Example 3: Specific category
    # example_3_specific_category()

    # Example 4: Custom URL (be careful!)
    # example_4_custom_url()

    # Example 5: Batch processing
    # example_5_batch_processing()


if __name__ == "__main__":
    main()
