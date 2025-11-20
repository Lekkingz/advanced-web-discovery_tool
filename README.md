# 🌐 Advanced Web Discovery Tool

A powerful Python-based tool for discovering websites, subdomains, and web services across the internet. Perfect for security researchers, penetration testers, and network administrators.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Linux-lightgrey.svg)

## 🚀 Features

- **🌐 Internet-Wide Scanning**: Discover web servers across random IP ranges
- **🔍 Search Engine Integration**: Find websites via multiple search engines
- **🎯 Subdomain Enumeration**: Bruteforce subdomains using DNS queries
- **⚡ High Performance**: Async scanning with configurable concurrency
- **📊 Multiple Output Formats**: JSON and CSV export capabilities
- **🛡️ Safe Scanning**: Built-in safeguards and ethical scanning practices

## 📋 Requirements

- Python 3.8+
- Kali Linux (recommended) or any Linux distribution
- Required packages listed in `requirements.txt`

## ⚡ Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/Lekkingz/advanced-web-discovery_tool.git
cd advanced-web-discovery

# Install dependencies
pip3 install -r requirements.txt

# Make script executable
chmod +x src/web_discoverer.py

# Run with default settings (100 IPs, 50 threads)
python3 src/web_discoverer.py

# Scan more IPs with custom output
python3 src/web_discoverer.py --ips 200 --threads 75 --output my_scan

# Use custom website list
echo "example.com" > targets.txt
echo "github.com" >> targets.txt
python3 src/web_discoverer.py -f targets.txt


##🛠️ Advanced Usage
 Command Line Options in bash
usage: web_discoverer.py [-h] [-i IPS] [-t THREADS] [-o OUTPUT]

Advanced Web Discovery Tool

options:
  -h, --help            show this help message and exit
  -i IPS, --ips IPS     Number of random IPs to scan (default: 100)
  -t THREADS, --threads THREADS
                        Max concurrent connections (default: 50)
  -o OUTPUT, --output OUTPUT
                        Output filename (default: discovered_sites)

#Example Scenarios
Network Reconnaissance:

python3 src/web_discoverer.py --ips 500 --threads 100 --output network_scan

#Subdomain Discovery:

'python3 src/web_discoverer.py'

# Modify keywords in the script for targeted discovery
python3 src/web_discoverer.py --ips 50

#For quick setup on Kali Linux:
'chmod +x install.sh'

'./install.sh'



##⚠️ Legal and Ethical Usage
Important: This tool is designed for:

✅ Security research

✅ Penetration testing (with permission)

✅ Network administration

✅ Educational purposes

Prohibited:

❌ Scanning networks without explicit permission

❌ Malicious activities

❌ Harassment or attacks

Always ensure you have proper authorization before scanning any network.


##🙏 Acknowledgments
Inspired by various open-source reconnaissance tools

Built with Python's amazing async ecosystem

Community contributions and feedback.

