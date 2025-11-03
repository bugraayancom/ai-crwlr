#!/usr/bin/env python3
"""
Notes Manager for AI Research Crawler
Handles creation, storage, and retrieval of notes from papers
"""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class NotesManager:
    """Manages notes for research papers"""

    def __init__(self, notes_file: str = "ai_papers/notes.json"):
        """
        Initialize notes manager

        Args:
            notes_file: Path to JSON file for storing notes
        """
        self.notes_file = Path(notes_file)
        self.notes_file.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_notes_file()

    def _ensure_notes_file(self):
        """Create notes file if it doesn't exist"""
        if not self.notes_file.exists():
            self._save_notes([])

    def _load_notes(self) -> List[Dict]:
        """Load all notes from file"""
        try:
            with open(self.notes_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading notes: {e}")
            return []

    def _save_notes(self, notes: List[Dict]):
        """Save notes to file"""
        try:
            with open(self.notes_file, 'w', encoding='utf-8') as f:
                json.dump(notes, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Error saving notes: {e}")
            raise

    def add_note(
        self,
        paper_filename: str,
        note_text: str,
        selected_text: Optional[str] = None,
        source_type: str = "manual",  # manual, summary, pdf
        category: Optional[str] = None,
        color: str = "yellow"
    ) -> Dict:
        """
        Add a new note

        Args:
            paper_filename: Name of the PDF file
            note_text: User's note/comment
            selected_text: Text that was selected (highlighted)
            source_type: Where the note came from (manual/summary/pdf)
            category: Optional category/tag
            color: Color code for highlighting (yellow/green/blue/red)

        Returns:
            Created note dictionary
        """
        notes = self._load_notes()

        note = {
            'id': str(uuid.uuid4()),
            'paper_filename': paper_filename,
            'note_text': note_text,
            'selected_text': selected_text,
            'source_type': source_type,
            'category': category,
            'color': color,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }

        notes.append(note)
        self._save_notes(notes)

        logger.info(f"Added note {note['id']} for paper {paper_filename}")
        return note

    def get_notes_for_paper(self, paper_filename: str) -> List[Dict]:
        """Get all notes for a specific paper"""
        notes = self._load_notes()
        return [n for n in notes if n['paper_filename'] == paper_filename]

    def get_all_notes(self) -> List[Dict]:
        """Get all notes"""
        return self._load_notes()

    def get_note_by_id(self, note_id: str) -> Optional[Dict]:
        """Get a specific note by ID"""
        notes = self._load_notes()
        for note in notes:
            if note['id'] == note_id:
                return note
        return None

    def update_note(
        self,
        note_id: str,
        note_text: Optional[str] = None,
        category: Optional[str] = None,
        color: Optional[str] = None
    ) -> Optional[Dict]:
        """
        Update an existing note

        Args:
            note_id: ID of note to update
            note_text: New note text (if provided)
            category: New category (if provided)
            color: New color (if provided)

        Returns:
            Updated note or None if not found
        """
        notes = self._load_notes()

        for i, note in enumerate(notes):
            if note['id'] == note_id:
                if note_text is not None:
                    note['note_text'] = note_text
                if category is not None:
                    note['category'] = category
                if color is not None:
                    note['color'] = color

                note['updated_at'] = datetime.now().isoformat()
                notes[i] = note
                self._save_notes(notes)

                logger.info(f"Updated note {note_id}")
                return note

        logger.warning(f"Note {note_id} not found")
        return None

    def delete_note(self, note_id: str) -> bool:
        """
        Delete a note

        Args:
            note_id: ID of note to delete

        Returns:
            True if deleted, False if not found
        """
        notes = self._load_notes()
        original_length = len(notes)
        notes = [n for n in notes if n['id'] != note_id]

        if len(notes) < original_length:
            self._save_notes(notes)
            logger.info(f"Deleted note {note_id}")
            return True

        logger.warning(f"Note {note_id} not found")
        return False

    def search_notes(self, query: str) -> List[Dict]:
        """
        Search notes by text

        Args:
            query: Search query

        Returns:
            List of matching notes
        """
        notes = self._load_notes()
        query_lower = query.lower()

        results = []
        for note in notes:
            # Search in note text and selected text
            if (query_lower in note.get('note_text', '').lower() or
                query_lower in note.get('selected_text', '').lower()):
                results.append(note)

        return results

    def get_notes_by_category(self, category: str) -> List[Dict]:
        """Get all notes in a specific category"""
        notes = self._load_notes()
        return [n for n in notes if n.get('category') == category]

    def get_statistics(self) -> Dict:
        """Get notes statistics"""
        notes = self._load_notes()

        # Count by source type
        source_counts = {}
        for note in notes:
            source = note.get('source_type', 'manual')
            source_counts[source] = source_counts.get(source, 0) + 1

        # Count by category
        category_counts = {}
        for note in notes:
            category = note.get('category', 'Uncategorized')
            category_counts[category] = category_counts.get(category, 0) + 1

        # Count by paper
        paper_counts = {}
        for note in notes:
            paper = note.get('paper_filename', 'Unknown')
            paper_counts[paper] = paper_counts.get(paper, 0) + 1

        return {
            'total_notes': len(notes),
            'by_source': source_counts,
            'by_category': category_counts,
            'by_paper': paper_counts,
            'papers_with_notes': len(paper_counts)
        }


if __name__ == '__main__':
    # Test the notes manager
    manager = NotesManager()

    # Add a test note
    note = manager.add_note(
        paper_filename="test_paper.pdf",
        note_text="Bu çok ilginç bir bulgu!",
        selected_text="Transformer modelleri dikkat mekanizması kullanır",
        source_type="summary",
        category="Metodoloji",
        color="yellow"
    )

    print(f"Created note: {note['id']}")

    # Get notes for paper
    notes = manager.get_notes_for_paper("test_paper.pdf")
    print(f"Found {len(notes)} notes for paper")

    # Get statistics
    stats = manager.get_statistics()
    print(f"Statistics: {json.dumps(stats, indent=2, ensure_ascii=False)}")
