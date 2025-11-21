#!/usr/bin/env python3
import socket
import requests
import asyncio
import aiohttp
import json
import time
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
import dns.resolver
import ipaddress
import argparse
import sys

class TargetedServerScanner:
    def __init__(self):
        self.results = []
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
        ]
    
    def resolve_target(self, target):
        """Resolve domain to IP or validate IP"""
        try:
            # Check if it's an IP address
            ipaddress.ip_address(target)
            return target, 'ip'
        except ValueError:
            # It's probably a domain
            try:
                ip = socket.gethostbyname(target)
                return ip, 'domain'
            except socket.gaierror:
                return None, 'invalid'
    
    async def scan_single_target(self, target, session):
        """Scan a single target (IP or domain)"""
        # Resolve target first
        resolved_ip, target_type = self.resolve_target(target)
        
        if not resolved_ip:
            result = {
                'target': target,
                'resolved_ip': 'N/A',
                'type': 'invalid',
                'status': 'DNS Resolution Failed',
                'services': []
            }
            self.results.append(result)
            print(f"❌ {target} → DNS Resolution Failed")
            return
        
        print(f"🔍 Scanning {target} ({resolved_ip})...")
        
        services_found = []
        common_ports = [80, 443, 8080, 8443, 3000, 5000, 8000, 9000]
        
        for port in common_ports:
            try:
                protocol = "https" if port in [443, 8443] else "http"
                url = f"{protocol}://{resolved_ip}:{port}" if port not in [80, 443] else f"{protocol}://{resolved_ip}"
                
                headers = {'User-Agent': 'Mozilla/5.0 (compatible; Scanner)'}
                
                async with session.get(url, headers=headers, timeout=5, ssl=False) as response:
                    # Get page title
                    html = await response.text()
                    title = await self.extract_title(html)
                    
                    # Get server info
                    server = response.headers.get('Server', 'Unknown')
                    content_type = response.headers.get('Content-Type', 'Unknown')
                    
                    service_info = {
                        'port': port,
                        'protocol': protocol,
                        'url': url,
                        'status_code': response.status,
                        'server': server,
                        'title': title[:100] if title else 'No Title',
                        'content_type': content_type
                    }
                    
                    services_found.append(service_info)
                    print(f"   ✅ Port {port}: {server} - '{title}'")
                    
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                continue
        
        # Also try the domain directly if it's a domain
        if target_type == 'domain':
            try:
                for protocol in ['http', 'https']:
                    url = f"{protocol}://{target}"
                    headers = {'User-Agent': 'Mozilla/5.0 (compatible; Scanner)'}
                    
                    async with session.get(url, headers=headers, timeout=5, ssl=False) as response:
                        html = await response.text()
                        title = await self.extract_title(html)
                        server = response.headers.get('Server', 'Unknown')
                        
                        service_info = {
                            'port': 443 if protocol == 'https' else 80,
                            'protocol': protocol,
                            'url': url,
                            'status_code': response.status,
                            'server': server,
                            'title': title[:100] if title else 'No Title',
                            'content_type': response.headers.get('Content-Type', 'Unknown')
                        }
                        
                        # Only add if not already found via IP
                        if not any(s['port'] == service_info['port'] for s in services_found):
                            services_found.append(service_info)
                            print(f"   ✅ Domain {protocol}: {server} - '{title}'")
                            
            except Exception as e:
                pass
        
        result = {
            'target': target,
            'resolved_ip': resolved_ip,
            'type': target_type,
            'status': 'Success' if services_found else 'No services found',
            'services': services_found,
            'timestamp': time.time()
        }
        
        self.results.append(result)
        
        if services_found:
            print(f"✅ {target} → Found {len(services_found)} services")
        else:
            print(f"❌ {target} → No web services found")
    
    async def extract_title(self, html):
        """Extract page title from HTML"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            title = soup.title
            return title.string.strip() if title else 'No Title'
        except:
            return 'No Title'
    
    async def scan_multiple_targets(self, targets, max_concurrent=10):
        """Scan multiple targets concurrently"""
        print(f"🎯 Scanning {len(targets)} targets...")
        print("=" * 50)
        
        connector = aiohttp.TCPConnector(limit=max_concurrent, verify_ssl=False)
        timeout = aiohttp.ClientTimeout(total=10)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            tasks = [self.scan_single_target(target, session) for target in targets]
            await asyncio.gather(*tasks, return_exceptions=True)
    
    def get_subdomains(self, domain, wordlist=None):
        """Find subdomains for a domain"""
        if wordlist is None:
            wordlist = ['www', 'mail', 'ftp', 'admin', 'test', 'dev', 'api', 'blog', 'shop', 'app', 'cdn', 'static']
        
        print(f"🔍 Finding subdomains for {domain}...")
        subdomains = []
        
        for sub in wordlist:
            try:
                target = f"{sub}.{domain}"
                result = dns.resolver.resolve(target, 'A')
                for ip in result:
                    subdomains.append({
                        'subdomain': target,
                        'ip': str(ip)
                    })
                    print(f"   ✅ Subdomain: {target} → {ip}")
            except:
                continue
        
        return subdomains
    
    def save_results(self, filename='target_scan_results.json'):
        """Save results to JSON file"""
        if self.results:
            with open(filename, 'w') as f:
                json.dump(self.results, f, indent=2)
            print(f"💾 Results saved to {filename}")
            
            # Also save summary to text file
            summary_file = filename.replace('.json', '_summary.txt')
            with open(summary_file, 'w') as f:
                f.write("TARGET SCAN SUMMARY\n")
                f.write("=" * 50 + "\n")
                for result in self.results:
                    f.write(f"\nTarget: {result['target']}\n")
                    f.write(f"Resolved IP: {result['resolved_ip']}\n")
                    f.write(f"Type: {result['type']}\n")
                    f.write(f"Status: {result['status']}\n")
                    f.write("Services found:\n")
                    for service in result['services']:
                        f.write(f"  - {service['url']} ({service['server']}) - {service['title']}\n")
                    f.write("-" * 30 + "\n")
            
            print(f"📄 Summary saved to {summary_file}")
        else:
            print("❌ No results to save")

def main():
    parser = argparse.ArgumentParser(description='Targeted Server Scanner - Scan specific IPs or domains')
    parser.add_argument('targets', nargs='*', help='IP addresses or domains to scan')
    parser.add_argument('-f', '--file', help='File containing targets (one per line)')
    parser.add_argument('-s', '--subdomains', action='store_true', help='Find subdomains for domains')
    parser.add_argument('-t', '--threads', type=int, default=10, help='Max concurrent connections')
    parser.add_argument('-o', '--output', default='target_scan', help='Output filename')
    
    args = parser.parse_args()
    
    scanner = TargetedServerScanner()
    targets = []
    
    # Get targets from command line arguments
    if args.targets:
        targets.extend(args.targets)
    
    # Get targets from file
    if args.file:
        try:
            with open(args.file, 'r') as f:
                file_targets = [line.strip() for line in f if line.strip()]
                targets.extend(file_targets)
                print(f"📁 Loaded {len(file_targets)} targets from {args.file}")
        except FileNotFoundError:
            print(f"❌ File {args.file} not found!")
            return
    
    # If no targets provided, ask interactively
    if not targets:
        print("🎯 Enter targets to scan (IPs or domains, space-separated):")
        user_input = input().strip()
        if user_input:
            targets = user_input.split()
        else:
            print("❌ No targets provided!")
            return
    
    # Remove duplicates
    targets = list(set(targets))
    print(f"🎯 Targets to scan: {', '.join(targets)}")
    
    # Find subdomains if requested
    if args.subdomains:
        all_subdomains = []
        for target in targets[:]:  # Copy list to avoid modification during iteration
            ip, target_type = scanner.resolve_target(target)
            if target_type == 'domain':
                subdomains = scanner.get_subdomains(target)
                all_subdomains.extend([sub['subdomain'] for sub in subdomains])
                targets.extend([sub['subdomain'] for sub in subdomains])
        
        if all_subdomains:
            print(f"🔍 Found {len(all_subdomains)} subdomains")
    
    # Remove duplicates again after adding subdomains
    targets = list(set(targets))
    
    # Scan all targets
    asyncio.run(scanner.scan_multiple_targets(targets, max_concurrent=args.threads))
    
    # Save results
    output_file = f"{args.output}.json"
    scanner.save_results(output_file)
    
    # Print summary
    print("\n" + "=" * 50)
    print("📊 SCAN SUMMARY")
    print("=" * 50)
    
    total_services = 0
    for result in scanner.results:
        services_count = len(result['services'])
        total_services += services_count
        status_icon = "✅" if services_count > 0 else "❌"
        print(f"{status_icon} {result['target']} → {services_count} services")
    
    print(f"\n🎯 Total targets: {len(scanner.results)}")
    print(f"🌐 Total services found: {total_services}")

if __name__ == "__main__":
    main()
