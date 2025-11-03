#!/bin/bash
# Convenience script to run the crawler with virtual environment

# Activate virtual environment
source venv/bin/activate

# Run the crawler with provided arguments
if [ "$1" == "example" ]; then
    python example.py
elif [ "$1" == "main" ]; then
    python ai_research_crawler.py
else
    echo "Usage: ./run_crawler.sh [example|main]"
    echo ""
    echo "  example - Run example usage script"
    echo "  main    - Run main crawler script"
fi

# Deactivate virtual environment
deactivate
