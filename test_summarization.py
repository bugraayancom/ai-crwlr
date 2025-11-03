#!/usr/bin/env python3
"""
Test script for summarization feature
"""

from crawler_with_summarizer import EnhancedAIResearchCrawler
import config
from pathlib import Path

def test_summarization():
    """Test PDF summarization on existing papers"""

    print("\n" + "="*60)
    print("Testing PDF Summarization")
    print("="*60 + "\n")

    # Initialize crawler
    crawler = EnhancedAIResearchCrawler(
        output_dir="ai_papers",
        openai_api_key=config.OPENAI_API_KEY,
        summarize=True
    )

    # Find first PDF
    papers_dir = Path("ai_papers")
    pdf_files = list(papers_dir.glob("*.pdf"))

    if not pdf_files:
        print("❌ No PDF files found. Run example.py first to download papers.")
        return

    # Test on first paper
    test_pdf = pdf_files[0]
    print(f"Testing with: {test_pdf.name}\n")

    # Summarize
    summary_path = crawler.summarize_existing_pdf(str(test_pdf))

    if summary_path:
        print(f"\n✅ Success! Summary created at:")
        print(f"   {summary_path}")

        # Display summary
        print("\n" + "="*60)
        print("SUMMARY PREVIEW")
        print("="*60 + "\n")

        with open(summary_path, 'r', encoding='utf-8') as f:
            summary = f.read()
            # Print first 500 characters
            print(summary[:800] + "...\n")

        print("="*60)
        print(f"Full summary saved to: {summary_path}")
        print("="*60)

    else:
        print("\n❌ Failed to create summary")

if __name__ == "__main__":
    test_summarization()
