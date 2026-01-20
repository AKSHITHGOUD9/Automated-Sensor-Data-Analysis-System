#!/bin/bash

# Quick analysis script for ESSPI sensor data
# Usage: ./run_analysis.sh

echo "🚀 Starting ESSPI Sensor Data Analysis..."
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Check if required packages are installed
python3 -c "import pandas, numpy, matplotlib, seaborn" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Required packages not found. Installing..."
    pip3 install -r requirements.txt
fi

# Run complete automation workflow (uses data/ folder by default)
python3 automation_workflow.py

echo ""
echo "✅ Analysis complete! Check the 'output' directory for results."
