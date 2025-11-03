#!/bin/bash

echo "============================================================"
echo "  AI Research Crawler - Web Interface"
echo "============================================================"
echo ""
echo "Starting Flask web application..."
echo ""
echo "Access the interface at:"
echo "  http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo "============================================================"
echo ""

# Activate virtual environment and run
source venv/bin/activate
python web_app.py
