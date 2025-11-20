#!/usr/bin/env python3
import requests
import socket
import asyncio
import aiohttp
import json
import random
import time
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
import dns.resolver
import subprocess
import argparse
import ipaddress

class AdvancedWebDiscoverer:
    def __init__(self):
        self.discovered_sites = []
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        ]
    
    def generate_random_ips(self, count=100):
        """Generate random IPs to scan - SAFE MODE"""
        print(f"🎲 Generating {count} random IPs...")
        ips = []
        
        # Use safer IP ranges (avoid sensitive networks)
        safe_ranges = [
            "1.0.0.0/8", "2.0.0.0/8", "3.0.0.0/8", 
            "8.0.0.0/8", "9.0.0.0/8", "13.0.0.0/8"
        ]
        
        for _ in range(count):
            # Pick a random safe range
            network = ipaddress.ip_network(random.choice(safe_ranges))
            # Generate random IP within that network
            ip = str(network[random.randint(0, network.num_addresses - 1)])
            # Skip network/broadcast addresses
            if not ip.endswith(('.0', '.255')):
                ips.append(ip)
        
        return ips
    
    async def scan_ip_async(self, ip, session):
        """Scan a single IP for web services"""
        try:
            for port in [80, 443, 8080, 8443]:
                try:
                    protocol = "https" if port == 443 else "http"
                    url = f"{protocol}://{ip}:{port}" if port not in [80, 443] else f"{protocol}://{ip}"
                    
                    headers = {'User-Agent': random.choice(self.user_agents)}
                    
                    async with session.get(url, headers=headers, timeout=5, ssl=False) as response:
                        if response.status < 400:  # Success or redirect
                            # Get page title
                            html = await response.text()
                            title = await self.extract_title(html)
                            
                            # Get server info
                            server = response.headers.get('Server', 'Unknown')
                            content_type = response.headers.get('Content-Type', 'Unknown')
                            
                            site_info = {
                                'ip': ip,
                                'port': port,
                                'url': url,
                                'server': server,
                                'title': title[:100] if title else 'No Title',
                                'status_code': response.status,
                                'content_type': content_type,
                                'timestamp': time.time(),
                                'type': 'website'
                            }
                            
                            self.discovered_sites.append(site_info)
                            print(f"🎯 Found: {url} | Server: {server} | Title: {title}")
                            break  # Stop after first successful port
                            
                except asyncio.TimeoutError:
                    continue
                except Exception as e:
                    continue
                    
        except Exception as e:
            pass
    
    async def extract_title(self, html):
        """Extract page title from HTML"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            title = soup.title
            return title.string.strip() if title else 'No Title'
        except:
            return 'No Title'
    
    async def mass_scan(self, ip_list, max_concurrent=50):
        """Mass scan IP addresses"""
        print(f"🔍 Scanning {len(ip_list)} IPs for web servers...")
        
        connector = aiohttp.TCPConnector(limit=max_concurrent, verify_ssl=False)
        timeout = aiohttp.ClientTimeout(total=10)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            tasks = [self.scan_ip_async(ip, session) for ip in ip_list]
            await asyncio.gather(*tasks, return_exceptions=True)
    
    def search_engines_discovery(self, keywords, pages=2):
        """Discover sites via search engines"""
        print("🌐 Searching via search engines...")
        discovered = []
        
        for keyword in keywords:
            try:
                # Use DuckDuckGo (no API needed)
                url = f"https://html.duckduckgo.com/html/?q={keyword}"
                headers = {'User-Agent': random.choice(self.user_agents)}
                
                response = requests.get(url, headers=headers, timeout=10)
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Extract results
                for link in soup.find_all('a', class_='result__url'):
                    discovered_url = link.get('href')
                    if discovered_url and discovered_url.startswith('http'):
                        # Clean the URL
                        clean_url = discovered_url.split('//')[-1].split('/')[0]
                        discovered.append(clean_url)
                        print(f"🔍 Search found: {clean_url}")
                        
            except Exception as e:
                print(f"⚠️ Search error for '{keyword}': {e}")
        
        return list(set(discovered))  # Remove duplicates
    
    def dns_bruteforce(self, domain, wordlist=None):
        """Bruteforce subdomains"""
        print(f"🎯 Enumerating subdomains for {domain}...")
        
        if wordlist is None:
            wordlist = ['www', 'mail', 'ftp', 'admin', 'test', 'dev', 'api', 'blog', 'shop', 'app']
        
        subdomains = []
        for sub in wordlist:
            try:
                target = f"{sub}.{domain}"
                result = dns.resolver.resolve(target, 'A')
                for ip in result:
                    subdomain_info = {
                        'subdomain': target, 
                        'ip': str(ip),
                        'type': 'subdomain'
                    }
                    subdomains.append(subdomain_info)
                    print(f"🔍 Found subdomain: {target} → {ip}")
            except:
                pass
        
        return subdomains
    
    def save_results(self, filename='discovered_sites.json'):
        """Save discovered sites"""
        if self.discovered_sites:
            with open(filename, 'w') as f:
                json.dump(self.discovered_sites, f, indent=2)
            print(f"💾 Saved {len(self.discovered_sites)} sites to {filename}")
            
            # Also save as CSV
            csv_filename = filename.replace('.json', '.csv')
            try:
                with open(csv_filename, 'w') as f:
                    f.write("IP,Port,URL,Server,Title,Status_Code,Content_Type,Type\n")
                    for site in self.discovered_sites:
                        # Handle different data structures
                        ip = site.get('ip', 'N/A')
                        port = site.get('port', 'N/A')
                        url = site.get('url', site.get('subdomain', 'N/A'))
                        server = site.get('server', 'N/A')
                        title = site.get('title', 'N/A')
                        status_code = site.get('status_code', 'N/A')
                        content_type = site.get('content_type', 'N/A')
                        site_type = site.get('type', 'website')
                        
                        # Clean data for CSV
                        ip = f"\"{ip}\"" if ip != 'N/A' else 'N/A'
                        url = f"\"{url}\"" if url != 'N/A' else 'N/A'
                        server = f"\"{server}\"" if server != 'N/A' else 'N/A'
                        title = f"\"{title.replace('"', "'")}\"" if title != 'N/A' else 'N/A'
                        content_type = f"\"{content_type}\"" if content_type != 'N/A' else 'N/A'
                        
                        f.write(f"{ip},{port},{url},{server},{title},{status_code},{content_type},{site_type}\n")
                
                print(f"💾 Also saved as {csv_filename}")
            except Exception as e:
                print(f"⚠️ Error saving CSV: {e}")
        else:
            print("❌ No sites discovered to save.")

async def main():
    parser = argparse.ArgumentParser(description='Advanced Web Discovery Tool')
    parser.add_argument('-i', '--ips', type=int, default=100, help='Number of random IPs to scan')
    parser.add_argument('-t', '--threads', type=int, default=50, help='Max concurrent connections')
    parser.add_argument('-o', '--output', default='discovered_sites', help='Output filename')
    
    args = parser.parse_args()
    
    discoverer = AdvancedWebDiscoverer()
    
    print("🚀 Starting Advanced Web Discovery...")
    print("=" * 50)
    
    # Method 1: Random IP scanning
    random_ips = discoverer.generate_random_ips(args.ips)
    await discoverer.mass_scan(random_ips, max_concurrent=args.threads)
    
    # Method 2: Search engine discovery
    keywords = [
        'unique websites', 
        'personal blog', 
        'development server',
        'test environment',
        'hidden services'
    ]
    search_results = discoverer.search_engines_discovery(keywords)
    
    # Add search results to discovered sites
    for domain in search_results:
        try:
            ip = socket.gethostbyname(domain)
            site_info = {
                'ip': ip,
                'port': 443,
                'url': f"https://{domain}",
                'server': 'Unknown (from search)',
                'title': 'Unknown (from search)',
                'status_code': 200,
                'content_type': 'Unknown',
                'timestamp': time.time(),
                'type': 'search_result'
            }
            discoverer.discovered_sites.append(site_info)
        except:
            pass
    
    # Method 3: Subdomain enumeration (optional)
    print("\n🎯 Want to enumerate subdomains? (y/n)")
    choice = input().strip().lower()
    if choice == 'y':
        print("Enter domain to scan (e.g., example.com): ")
        domain = input().strip()
        if domain:
            subdomains = discoverer.dns_bruteforce(domain)
            discoverer.discovered_sites.extend(subdomains)
    
    # Save all results
    output_file = f"{args.output}.json"
    discoverer.save_results(output_file)
    
    print("=" * 50)
    print(f"✅ Discovery complete!")
    print(f"📊 Total sites discovered: {len(discoverer.discovered_sites)}")
    
    if discoverer.discovered_sites:
        print("\n🎯 Sample discoveries:")
        for site in discoverer.discovered_sites[:5]:
            site_type = site.get('type', 'website')
            if site_type == 'subdomain':
                print(f"   • {site['subdomain']} → {site['ip']} (subdomain)")
            else:
                print(f"   • {site['url']} → {site['ip']}:{site.get('port', 'N/A')}")

if __name__ == "__main__":
    asyncio.run(main())
