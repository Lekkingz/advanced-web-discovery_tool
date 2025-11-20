#!/bin/bash

# Advanced Web Discovery Tool - Installation Script
echo "🚀 Installing Advanced Web Discovery Tool..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅ Python $PYTHON_VERSION detected"

# Install system dependencies
echo "📦 Installing system dependencies..."
sudo apt update
sudo apt install -y python3-pip masscan zmap amass sublist3r dnsutils

# Install Python packages
echo "🐍 Installing Python packages..."
pip3 install -r requirements.txt

# Make scripts executable
chmod +x src/web_discoverer.py
chmod +x install.sh

echo "✅ Installation complete!"
echo ""
echo "🎯 Quick start:"
echo "   python3 src/web_discoverer.py --ips 50 --threads 20"
echo ""
echo "📖 For more options:"
echo "   python3 src/web_discoverer.py --help"
EOL

chmod +x install.sh
