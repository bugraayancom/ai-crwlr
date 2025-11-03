#!/usr/bin/env python3
"""
Web Interface for AI Research Crawler
Flask-based UI for crawling and reading papers
"""

from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
from pathlib import Path
import logging
import json
from datetime import datetime
from crawler_with_summarizer import EnhancedAIResearchCrawler
from notes_manager import NotesManager
import config
import threading

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = 'ai-crawler-secret-key-2025'

# Global crawler instance
crawler = None
notes_manager = None

crawl_status = {
    'running': False,
    'progress': 0,
    'total': 0,
    'current_paper': '',
    'logs': []
}


def get_crawler():
    """Get or create crawler instance"""
    global crawler
    if crawler is None:
        crawler = EnhancedAIResearchCrawler(
            output_dir=config.OUTPUT_DIR,
            openai_api_key=config.OPENAI_API_KEY,
            summarize=True
        )
    return crawler


def get_notes_manager():
    """Get or create notes manager instance"""
    global notes_manager
    if notes_manager is None:
        notes_manager = NotesManager()
    return notes_manager


def get_papers_list():
    """Get list of downloaded papers"""
    papers_dir = Path(config.OUTPUT_DIR)
    summaries_dir = papers_dir / "summaries"

    papers = []

    if papers_dir.exists():
        for pdf_file in papers_dir.glob("*.pdf"):
            # Look for summary and info files
            summary_file = summaries_dir / (pdf_file.stem + "_OZET.md")
            info_file = summaries_dir / (pdf_file.stem + "_INFO.txt")

            paper_info = {
                'filename': pdf_file.name,
                'size': pdf_file.stat().st_size,
                'size_mb': round(pdf_file.stat().st_size / (1024 * 1024), 2),
                'modified': datetime.fromtimestamp(pdf_file.stat().st_mtime).strftime('%Y-%m-%d %H:%M'),
                'has_summary': summary_file.exists(),
                'has_info': info_file.exists()
            }

            # Read info if exists
            if info_file.exists():
                try:
                    with open(info_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                        for line in content.split('\n'):
                            if line.startswith('Başlık:'):
                                paper_info['title'] = line.replace('Başlık:', '').strip()
                            elif line.startswith('Yazarlar:'):
                                paper_info['authors'] = line.replace('Yazarlar:', '').strip()
                            elif line.startswith('Yıl:'):
                                paper_info['year'] = line.replace('Yıl:', '').strip()
                except:
                    pass

            papers.append(paper_info)

    # Sort by modified date (newest first)
    papers.sort(key=lambda x: x['modified'], reverse=True)

    return papers


@app.route('/')
def index():
    """Home page"""
    papers = get_papers_list()
    return render_template('index.html',
                         papers=papers,
                         total_papers=len(papers))


@app.route('/crawl', methods=['POST'])
def crawl():
    """Start crawling"""
    global crawl_status

    if crawl_status['running']:
        return jsonify({'error': 'Crawler already running'}), 400

    data = request.json
    query = data.get('query', '')
    max_results = int(data.get('max_results', 5))
    sources = data.get('sources', ['arxiv'])

    if not query:
        return jsonify({'error': 'Query required'}), 400

    # Reset status
    crawl_status = {
        'running': True,
        'progress': 0,
        'total': max_results,
        'current_paper': query,
        'logs': []
    }

    # Run crawler in background thread
    def run_crawler():
        global crawl_status
        try:
            crawler_instance = get_crawler()
            crawler_instance.search_and_download(
                query=query,
                max_results_per_source=max_results,
                sources=sources
            )
            crawl_status['running'] = False
            crawl_status['current_paper'] = 'Completed'
        except Exception as e:
            logger.error(f"Crawler error: {e}")
            crawl_status['running'] = False
            crawl_status['current_paper'] = f'Error: {str(e)}'

    thread = threading.Thread(target=run_crawler, daemon=True)
    thread.start()

    return jsonify({'status': 'started', 'query': query})


@app.route('/status')
def status():
    """Get crawl status"""
    return jsonify(crawl_status)


@app.route('/papers')
def papers():
    """Get papers list"""
    papers_list = get_papers_list()
    return jsonify(papers_list)


@app.route('/paper/<filename>')
def view_paper(filename):
    """View paper details"""
    papers_dir = Path(config.OUTPUT_DIR)
    summaries_dir = papers_dir / "summaries"

    pdf_path = papers_dir / filename
    if not pdf_path.exists():
        return "Paper not found", 404

    # Get summary
    summary_file = summaries_dir / (pdf_path.stem + "_OZET.md")
    summary_content = ""
    if summary_file.exists():
        with open(summary_file, 'r', encoding='utf-8') as f:
            summary_content = f.read()

    # Get info
    info_file = summaries_dir / (pdf_path.stem + "_INFO.txt")
    info_content = ""
    if info_file.exists():
        with open(info_file, 'r', encoding='utf-8') as f:
            info_content = f.read()

    return render_template('paper.html',
                         filename=filename,
                         summary=summary_content,
                         info=info_content)


@app.route('/view/<filename>')
def view_pdf(filename):
    """View PDF file inline"""
    papers_dir = Path(config.OUTPUT_DIR)
    pdf_path = papers_dir / filename

    if not pdf_path.exists():
        return "File not found", 404

    return send_file(pdf_path, mimetype='application/pdf')


@app.route('/download/<filename>')
def download_paper(filename):
    """Download PDF file"""
    papers_dir = Path(config.OUTPUT_DIR)
    pdf_path = papers_dir / filename

    if not pdf_path.exists():
        return "File not found", 404

    return send_file(pdf_path, as_attachment=True)


@app.route('/summarize/<filename>', methods=['POST'])
def summarize_paper(filename):
    """Create summary for existing paper"""
    papers_dir = Path(config.OUTPUT_DIR)
    pdf_path = papers_dir / filename

    if not pdf_path.exists():
        return jsonify({'error': 'Paper not found'}), 404

    try:
        crawler_instance = get_crawler()
        summary_path = crawler_instance.summarize_existing_pdf(str(pdf_path))

        if summary_path:
            return jsonify({'status': 'success', 'summary_path': str(summary_path)})
        else:
            return jsonify({'error': 'Failed to create summary'}), 500

    except Exception as e:
        logger.error(f"Error creating summary: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/stats')
def stats():
    """Get statistics"""
    papers_dir = Path(config.OUTPUT_DIR)
    summaries_dir = papers_dir / "summaries"

    total_papers = len(list(papers_dir.glob("*.pdf")))
    total_summaries = len(list(summaries_dir.glob("*_OZET.md")))

    total_size = sum(f.stat().st_size for f in papers_dir.glob("*.pdf"))
    total_size_mb = round(total_size / (1024 * 1024), 2)

    return jsonify({
        'total_papers': total_papers,
        'total_summaries': total_summaries,
        'total_size_mb': total_size_mb,
        'summaries_dir': str(summaries_dir)
    })


# ============= NOTES API ENDPOINTS =============

@app.route('/notes', methods=['GET'])
def get_notes():
    """Get all notes or notes for a specific paper"""
    paper_filename = request.args.get('paper')
    manager = get_notes_manager()

    if paper_filename:
        notes = manager.get_notes_for_paper(paper_filename)
    else:
        notes = manager.get_all_notes()

    return jsonify(notes)


@app.route('/notes', methods=['POST'])
def create_note():
    """Create a new note"""
    data = request.json

    if not data.get('paper_filename') or not data.get('note_text'):
        return jsonify({'error': 'paper_filename and note_text required'}), 400

    manager = get_notes_manager()

    try:
        note = manager.add_note(
            paper_filename=data['paper_filename'],
            note_text=data['note_text'],
            selected_text=data.get('selected_text'),
            source_type=data.get('source_type', 'manual'),
            category=data.get('category'),
            color=data.get('color', 'yellow')
        )
        return jsonify(note), 201
    except Exception as e:
        logger.error(f"Error creating note: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/notes/<note_id>', methods=['GET'])
def get_note(note_id):
    """Get a specific note"""
    manager = get_notes_manager()
    note = manager.get_note_by_id(note_id)

    if note:
        return jsonify(note)
    else:
        return jsonify({'error': 'Note not found'}), 404


@app.route('/notes/<note_id>', methods=['PUT'])
def update_note(note_id):
    """Update a note"""
    data = request.json
    manager = get_notes_manager()

    try:
        note = manager.update_note(
            note_id=note_id,
            note_text=data.get('note_text'),
            category=data.get('category'),
            color=data.get('color')
        )

        if note:
            return jsonify(note)
        else:
            return jsonify({'error': 'Note not found'}), 404
    except Exception as e:
        logger.error(f"Error updating note: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/notes/<note_id>', methods=['DELETE'])
def delete_note(note_id):
    """Delete a note"""
    manager = get_notes_manager()

    if manager.delete_note(note_id):
        return jsonify({'status': 'deleted'})
    else:
        return jsonify({'error': 'Note not found'}), 404


@app.route('/notes/search', methods=['GET'])
def search_notes():
    """Search notes"""
    query = request.args.get('q', '')

    if not query:
        return jsonify({'error': 'Query parameter q required'}), 400

    manager = get_notes_manager()
    results = manager.search_notes(query)

    return jsonify(results)


@app.route('/notes/category/<category>', methods=['GET'])
def get_notes_by_category(category):
    """Get notes by category"""
    manager = get_notes_manager()
    notes = manager.get_notes_by_category(category)

    return jsonify(notes)


@app.route('/notes/stats', methods=['GET'])
def notes_stats():
    """Get notes statistics"""
    manager = get_notes_manager()
    stats = manager.get_statistics()

    return jsonify(stats)


@app.route('/my-notes')
def my_notes():
    """View all notes page"""
    manager = get_notes_manager()
    notes = manager.get_all_notes()
    stats = manager.get_statistics()

    return render_template('notes.html',
                         notes=notes,
                         stats=stats)


if __name__ == '__main__':
    # Create directories
    Path(config.OUTPUT_DIR).mkdir(exist_ok=True)
    Path(config.OUTPUT_DIR, "summaries").mkdir(exist_ok=True)

    print("\n" + "="*60)
    print("AI Research Crawler - Web Interface")
    print("="*60)
    print(f"Access at: http://localhost:5001")
    print(f"Papers directory: {config.OUTPUT_DIR}")
    print(f"OpenAI API: {'Configured' if config.OPENAI_API_KEY else 'Not configured'}")
    print("="*60 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5001)
