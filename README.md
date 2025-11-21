## 🛠️ Tool Suite

This repository contains multiple web discovery tools:

### [web_discoverer.py](src/web_discoverer.py)
🌐 **Random Internet Discovery** - Find random websites across the internet

### [targeted_scanner.py](src/targeted_scanner.py)  
🎯 **Specific Target Scanner** - Scan individual IPs or domains in detail

### [range_scanner.py](src/range_scanner.py)
📡 **IP Range Scanner** - Discover all websites within IP ranges *(NEW!)*

## Quick Tool Selection Guide

| Use Case | Recommended Tool |
|----------|------------------|
| Finding random interesting websites | `web_discoverer.py` |
| Scanning specific targets | `targeted_scanner.py` |
| Network range scanning | `range_scanner.py` |
| Complete reconnaissance | Use all three tools |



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

**usage: range_scanner.py [-h] [-r {16,24,32}] [-t THREADS] [-o OUTPUT] [--reverse-dns] [--ports PORTS] target**

IP Range Website Scanner - Find all websites in an IP range

positional arguments:
  target                Target IP, IP range (CIDR), or domain

options:
  -h, --help            show this help message and exit
  -r {16,24,32}, --range {16,24,32}
                        IP range size: 16=/16 (65k IPs), 24=/24 (256 IPs), 32=single IP
  -t THREADS, --threads THREADS
                        Max concurrent connections (default: 50)
  -o OUTPUT, --output OUTPUT
                        Output filename
  --reverse-dns         Perform reverse DNS lookups
  --ports PORTS         Ports to scan (comma-separated, default: 80,443,8080,8443)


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

#######Basic Usage:
# Scan a single IP
python3 src/range_scanner.py 192.168.1.1

# Scan a CIDR range
python3 src/range_scanner.py 192.168.1.0/24

# Scan from a domain (automatically gets IP and scans /24 range)
python3 src/range_scanner.py example.com

######Network Administration
# Scan your local network for web services, sample:
python3 src/range_scanner.py 192.168.1.0/24

# Find all web interfaces on your network, sample:
python3 src/range_scanner.py 10.0.0.0/16 --ports 80,443,8080


#####Security Research
# Scan with reverse DNS to find domain names, sample:
python3 src/range_scanner.py 203.0.113.0/24 --reverse-dns

# Large-scale scanning with high concurrency, sample:
python3 src/range_scanner.py 198.51.100.0 --range 16 --threads 100


####Custom Scans
# Scan specific ports only
python3 src/range_scanner.py 192.168.1.1 --ports 80,443,3000,5000

# Save results with custom filename
python3 src/range_scanner.py 172.16.1.0/24 -o my_network_scan


###🔧 Advanced Usage
Scanning Large Ranges
For large ranges (/16 or larger), use appropriate thread counts:
# Scan /16 network efficiently
python3 src/range_scanner.py 10.0.0.0 --range 16 --threads 100

# Monitor progress with verbose output
python3 src/range_scanner.py 172.16.0.0/16 -t 75

##Integration with Other Tools:

# Combine with nmap for comprehensive scanning
nmap -sL 192.168.1.0/24 | grep "Nmap scan" | awk '{print $6}' | python3 src/range_scanner.py -f -

# Use in scripts for automated monitoring
python3 src/range_scanner.py 192.168.1.0/24 -o daily_scan_$(date +%Y%m%d)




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

