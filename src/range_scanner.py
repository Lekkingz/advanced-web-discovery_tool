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
import re

class IPRangeWebsiteScanner:
    def __init__(self):
        self.discovered_websites = []
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        ]
    
    def parse_ip_range(self, target):
        """Parse IP range from various formats"""
        try:
            # Check if it's a single IP
            ip = ipaddress.ip_address(target)
            return [str(ip)], 'single_ip'
        except ValueError:
            # Check if it's a CIDR range (e.g., 192.168.1.0/24)
            try:
                network = ipaddress.ip_network(target, strict=False)
                return [str(ip) for ip in network.hosts()], 'cidr'
            except ValueError:
                # Check if it's a domain - get its IP and create /24 range
                try:
                    ip = socket.gethostbyname(target)
                    network = ipaddress.ip_network(f"{ip}/24", strict=False)
                    return [str(ip) for ip in network.hosts()], 'domain_range'
                except socket.gaierror:
                    return [], 'invalid'
    
    def generate_range_from_ip(self, ip, range_size=24):
        """Generate IP range from a single IP"""
        try:
            network = ipaddress.ip_network(f"{ip}/{range_size}", strict=False)
            return [str(ip) for ip in network.hosts()], f'/{range_size}'
        except:
            return [], 'invalid'
    
    async def scan_ip_for_websites(self, ip, session):
        """Scan a single IP for web services"""
        services_found = []
        common_ports = [80, 443, 8080, 8443, 3000, 5000, 8000, 9000]
        
        for port in common_ports:
            try:
                protocol = "https" if port in [443, 8443] else "http"
                url = f"{protocol}://{ip}:{port}" if port not in [80, 443] else f"{protocol}://{ip}"
                
                headers = {'User-Agent': 'Mozilla/5.0 (compatible; RangeScanner)'}
                
                async with session.get(url, headers=headers, timeout=3, ssl=False) as response:
                    if response.status < 500:  # Accept success and client errors
                        # Get page title
                        html = await response.text()
                        title = await self.extract_title(html)
                        
                        # Get server info
                        server = response.headers.get('Server', 'Unknown')
                        content_type = response.headers.get('Content-Type', 'Unknown')
                        
                        # Try to get domain name via reverse DNS
                        try:
                            domain = socket.gethostbyaddr(ip)[0]
                        except:
                            domain = 'N/A'
                        
                        website_info = {
                            'ip': ip,
                            'domain': domain,
                            'port': port,
                            'protocol': protocol,
                            'url': url,
                            'status_code': response.status,
                            'server': server,
                            'title': title[:100] if title else 'No Title',
                            'content_type': content_type,
                            'timestamp': time.time()
                        }
                        
                        services_found.append(website_info)
                        
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                continue
        
        return services_found
    
    async def extract_title(self, html):
        """Extract page title from HTML"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            title = soup.title
            return title.string.strip() if title else 'No Title'
        except:
            return 'No Title'
    
    async def scan_ip_range(self, ip_list, max_concurrent=50):
        """Scan a range of IPs for websites"""
        print(f"🔍 Scanning {len(ip_list)} IPs for web services...")
        print("=" * 60)
        
        connector = aiohttp.TCPConnector(limit=max_concurrent, verify_ssl=False)
        timeout = aiohttp.ClientTimeout(total=5)
        
        total_found = 0
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            tasks = [self.scan_ip_for_websites(ip, session) for ip in ip_list]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for i, services in enumerate(results):
                if services and isinstance(services, list):
                    self.discovered_websites.extend(services)
                    total_found += len(services)
                    
                    # Show progress for larger scans
                    if len(ip_list) > 50 and (i + 1) % 50 == 0:
                        print(f"📊 Scanned {i + 1}/{len(ip_list)} IPs, found {total_found} services...")
        
        return total_found
    
    def reverse_dns_scan(self, ip_range):
        """Perform reverse DNS lookup to find domains in IP range"""
        print("🔍 Performing reverse DNS lookups...")
        domains_found = []
        
        for ip in ip_range[:100]:  # Limit to first 100 for performance
            try:
                domain = socket.gethostbyaddr(ip)[0]
                if domain and domain != ip:
                    domains_found.append({
                        'ip': ip,
                        'domain': domain,
                        'type': 'reverse_dns'
                    })
                    print(f"   ✅ {ip} → {domain}")
            except:
                continue
        
        return domains_found
    
    def save_results(self, filename='ip_range_scan.json'):
        """Save results to JSON and CSV files"""
        if self.discovered_websites:
            # Save JSON
            with open(filename, 'w') as f:
                json.dump(self.discovered_websites, f, indent=2)
            print(f"💾 Results saved to {filename}")
            
            # Save CSV
            csv_filename = filename.replace('.json', '.csv')
            with open(csv_filename, 'w') as f:
                f.write("IP,Domain,Port,Protocol,URL,Server,Title,Status_Code,Content_Type\n")
                for site in self.discovered_websites:
                    f.write(f"\"{site['ip']}\",\"{site['domain']}\",{site['port']},\"{site['protocol']}\",\"{site['url']}\",\"{site['server']}\",\"{site['title']}\",{site['status_code']},\"{site['content_type']}\"\n")
            print(f"📊 CSV saved to {csv_filename}")
            
            # Save summary
            summary_filename = filename.replace('.json', '_summary.txt')
            with open(summary_filename, 'w') as f:
                f.write("IP RANGE SCAN SUMMARY\n")
                f.write("=" * 60 + "\n\n")
                
                # Group by IP
                ips = {}
                for site in self.discovered_websites:
                    if site['ip'] not in ips:
                        ips[site['ip']] = []
                    ips[site['ip']].append(site)
                
                for ip, sites in ips.items():
                    f.write(f"IP: {ip}\n")
                    if sites[0]['domain'] != 'N/A':
                        f.write(f"Domain: {sites[0]['domain']}\n")
                    f.write("Services:\n")
                    for site in sites:
                        f.write(f"  - {site['url']} ({site['server']}) - \"{site['title']}\"\n")
                    f.write("-" * 40 + "\n")
            
            print(f"📄 Summary saved to {summary_filename}")
        else:
            print("❌ No websites discovered to save")

def main():
    parser = argparse.ArgumentParser(description='IP Range Website Scanner - Find all websites in an IP range')
    parser.add_argument('target', help='Target IP, IP range (CIDR), or domain')
    parser.add_argument('-r', '--range', type=int, default=24, choices=[16, 24, 32], help='IP range size: 16=/16 (65k IPs), 24=/24 (256 IPs), 32=single IP')
    parser.add_argument('-t', '--threads', type=int, default=50, help='Max concurrent connections')
    parser.add_argument('-o', '--output', help='Output filename')
    parser.add_argument('--reverse-dns', action='store_true', help='Perform reverse DNS lookups')
    parser.add_argument('--ports', default='80,443,8080,8443', help='Ports to scan (comma-separated)')
    
    args = parser.parse_args()
    
    scanner = IPRangeWebsiteScanner()
    
    print("🌐 IP Range Website Scanner")
    print("=" * 60)
    
    # Parse the target
    ip_list, range_type = scanner.parse_ip_range(args.target)
    
    if not ip_list:
        print(f"❌ Invalid target: {args.target}")
        return
    
    # Adjust range based on user preference
    if args.range != 24 and range_type == 'single_ip':
        ip_list, range_type = scanner.generate_range_from_ip(args.target, args.range)
    
    print(f"🎯 Target: {args.target}")
    print(f"📡 Range Type: {range_type}")
    print(f"🔢 IPs to scan: {len(ip_list)}")
    
    if len(ip_list) > 1000:
        print("⚠️  Large range detected. This may take a while...")
        confirm = input("Continue? (y/N): ").strip().lower()
        if confirm != 'y':
            print("Scan cancelled.")
            return
    
    # Perform reverse DNS if requested
    reverse_dns_results = []
    if args.reverse_dns:
        reverse_dns_results = scanner.reverse_dns_scan(ip_list)
        print(f"🔍 Found {len(reverse_dns_results)} domains via reverse DNS")
    
    # Scan the IP range
    start_time = time.time()
    total_found = asyncio.run(scanner.scan_ip_range(ip_list, max_concurrent=args.threads))
    end_time = time.time()
    
    # Print results
    print("\n" + "=" * 60)
    print("📊 SCAN RESULTS")
    print("=" * 60)
    
    # Group by IP for display
    ip_services = {}
    for site in scanner.discovered_websites:
        if site['ip'] not in ip_services:
            ip_services[site['ip']] = []
        ip_services[site['ip']].append(site)
    
    for ip, services in list(ip_services.items())[:10]:  # Show first 10
        domain = services[0]['domain'] if services[0]['domain'] != 'N/A' else 'No domain'
        print(f"📍 {ip} ({domain}):")
        for service in services:
            print(f"   ✅ {service['url']} - {service['server']} - \"{service['title']}\"")
    
    if len(ip_services) > 10:
        print(f"   ... and {len(ip_services) - 10} more IPs with websites")
    
    # Save results
    output_file = args.output if args.output else f"range_scan_{args.target.replace('/', '_')}.json"
    scanner.save_results(output_file)
    
    # Final summary
    print("\n" + "=" * 60)
    print("🎯 SCAN COMPLETE")
    print("=" * 60)
    print(f"⏱️  Time taken: {end_time - start_time:.2f} seconds")
    print(f"🌐 IPs scanned: {len(ip_list)}")
    print(f"🏠 Websites found: {total_found}")
    print(f"📍 Unique IPs with websites: {len(ip_services)}")
    print(f"💾 Results saved to: {output_file}")

if __name__ == "__main__":
    main()
