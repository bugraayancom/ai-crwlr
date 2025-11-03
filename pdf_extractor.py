#!/usr/bin/env python3
"""
PDF Text Extractor
Extracts text content from PDF files for summarization
"""

import logging
from pathlib import Path
from typing import Optional
import PyPDF2

logger = logging.getLogger(__name__)


class PDFTextExtractor:
    """Extract text from PDF files"""

    def __init__(self, max_pages: int = 50):
        """
        Initialize PDF extractor

        Args:
            max_pages: Maximum number of pages to extract (to control costs)
        """
        self.max_pages = max_pages

    def extract_text(self, pdf_path: Path) -> Optional[str]:
        """
        Extract text from PDF file

        Args:
            pdf_path: Path to PDF file

        Returns:
            Extracted text or None if extraction fails
        """
        try:
            logger.info(f"Extracting text from: {pdf_path.name}")

            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                total_pages = len(pdf_reader.pages)
                pages_to_extract = min(total_pages, self.max_pages)

                logger.info(f"PDF has {total_pages} pages, extracting first {pages_to_extract} pages")

                text_parts = []

                for page_num in range(pages_to_extract):
                    try:
                        page = pdf_reader.pages[page_num]
                        text = page.extract_text()

                        if text.strip():
                            text_parts.append(text)

                    except Exception as e:
                        logger.warning(f"Error extracting page {page_num}: {e}")
                        continue

                full_text = "\n\n".join(text_parts)

                if not full_text.strip():
                    logger.error(f"No text could be extracted from {pdf_path.name}")
                    return None

                # Clean up the text
                full_text = self._clean_text(full_text)

                logger.info(f"Successfully extracted {len(full_text)} characters")
                return full_text

        except Exception as e:
            logger.error(f"Error reading PDF {pdf_path.name}: {e}")
            return None

    def _clean_text(self, text: str) -> str:
        """
        Clean extracted text

        Args:
            text: Raw extracted text

        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        lines = [line.strip() for line in text.split('\n')]
        lines = [line for line in lines if line]

        # Join lines
        cleaned = '\n'.join(lines)

        # Remove excessive newlines
        while '\n\n\n' in cleaned:
            cleaned = cleaned.replace('\n\n\n', '\n\n')

        return cleaned

    def extract_metadata(self, pdf_path: Path) -> dict:
        """
        Extract PDF metadata

        Args:
            pdf_path: Path to PDF file

        Returns:
            Dictionary with metadata
        """
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                metadata = {
                    'num_pages': len(pdf_reader.pages),
                    'title': None,
                    'author': None,
                    'subject': None,
                    'creator': None
                }

                if pdf_reader.metadata:
                    metadata['title'] = pdf_reader.metadata.get('/Title')
                    metadata['author'] = pdf_reader.metadata.get('/Author')
                    metadata['subject'] = pdf_reader.metadata.get('/Subject')
                    metadata['creator'] = pdf_reader.metadata.get('/Creator')

                return metadata

        except Exception as e:
            logger.error(f"Error extracting metadata from {pdf_path.name}: {e}")
            return {}
