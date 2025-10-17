#!/bin/bash
# Setup script for Organogenesis Monthly Report Generator

echo "=========================================="
echo "Organogenesis Report Generator Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"
echo ""

# Install dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✅ Created .env file"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file with your API credentials!"
    echo "   - TOGGL_API_TOKEN"
    echo "   - NOTION_API_TOKEN"
    echo "   - NOTION_PARENT_PAGE_ID"
    echo ""
else
    echo "✅ .env file already exists"
    echo ""
fi

# Create reports directory
echo "Creating reports directory..."
mkdir -p reports
echo "✅ Reports directory created"
echo ""

# Make scripts executable
echo "Setting file permissions..."
chmod +x generate_monthly_report.py
echo "✅ Scripts are now executable"
echo ""

echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API credentials"
echo "2. Prepare your estimates file (PDF or CSV)"
echo "3. Run: python3 generate_monthly_report.py estimates.pdf"
echo ""
echo "For help: python3 generate_monthly_report.py --help"
echo ""
