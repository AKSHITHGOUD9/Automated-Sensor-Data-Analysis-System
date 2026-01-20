#!/bin/bash

# Automated Setup Script for ESSPI Analysis Pipeline
# This sets up everything needed for automation

echo "🚀 ESSPI Automation Setup"
echo "========================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required. Please install Python 3.8+ first."
    exit 1
fi

echo "✓ Python found: $(python3 --version)"

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Create necessary directories
echo ""
echo "📁 Creating directories..."
mkdir -p output
mkdir -p temp
mkdir -p logs

echo "✓ Directories created"

# Test the workflow
echo ""
echo "🧪 Testing workflow..."
if [ -d "." ] && ls *.csv 1> /dev/null 2>&1; then
    python3 automation_workflow.py . --site-id "SetupTest" --box-id "Test1" --output "output/test"
    if [ $? -eq 0 ]; then
        echo "✓ Workflow test successful"
    else
        echo "⚠️  Workflow test had issues, but setup continues"
    fi
else
    echo "⚠️  No CSV files found for testing, skipping test"
fi

# Create cron job template
echo ""
echo "📋 Creating cron job template..."
cat > setup_cron.sh << 'EOF'
#!/bin/bash
# Add this to your crontab to run automation hourly:
# 0 * * * * /path/to/esspi/run_hourly.sh

cd "$(dirname "$0")"
python3 automation_workflow.py ./temp/ --output "./output/$(date +%Y-%m-%d-%H-%M-%S)" 2>&1 | tee "logs/run_$(date +%Y%m%d_%H%M%S).log"
EOF

chmod +x setup_cron.sh

echo "✓ Cron job template created: setup_cron.sh"

# Final instructions
echo ""
echo "✅ Setup Complete!"
echo ""
echo "Next Steps:"
echo "1. Review ARCHITECTURE.md for understanding"
echo "2. Set up n8n or Make.com workflow (see n8n_integration.md)"
echo "3. Configure Google Drive access"
echo "4. Test with sample files"
echo ""
echo "For manual testing, run:"
echo "  python3 automation_workflow.py /path/to/data --site-id \"SiteName\" --box-id \"Box1\""
echo ""
