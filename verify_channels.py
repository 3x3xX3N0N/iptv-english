"""
Verify IPTV channels by testing if URLs are accessible
Filters out broken/inaccessible channels
"""

import urllib.request
import urllib.error
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

INPUT_FILE = "english_channels.m3u"
OUTPUT_FILE = "verified_channels.m3u"
TIMEOUT = 10  # seconds
MAX_WORKERS = 20  # parallel connections

def test_url(url, timeout=TIMEOUT):
    """Test if a URL is accessible"""
    try:
        # Handle different URL schemes
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        with urllib.request.urlopen(req, timeout=timeout) as response:
            # Check if we can read at least some bytes
            response.read(1024)
            return True
    except (urllib.error.URLError, urllib.error.HTTPError, socket.timeout, 
            ConnectionError, OSError, Exception):
        return False

def parse_m3u(content):
    """Parse M3U file into list of (extinf, url) tuples"""
    lines = content.split('\n')
    channels = []
    current_extinf = None
    
    for line in lines:
        line = line.strip()
        
        if line.startswith('#EXTM3U'):
            continue
        elif line.startswith('#EXTINF'):
            current_extinf = line
        elif current_extinf and line and not line.startswith('#'):
            channels.append((current_extinf, line))
            current_extinf = None
    
    return channels

def verify_channels(channels):
    """Verify channels in parallel, return only working ones"""
    working_channels = []
    total = len(channels)
    
    print(f"\nTesting {total} channels with {MAX_WORKERS} parallel connections...")
    print(f"Timeout per channel: {TIMEOUT} seconds")
    print("=" * 60)
    
    start_time = time.time()
    completed = 0
    working = 0
    
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # Submit all tasks
        future_to_channel = {
            executor.submit(test_url, url): (extinf, url) 
            for extinf, url in channels
        }
        
        # Process completed tasks
        for future in as_completed(future_to_channel):
            extinf, url = future_to_channel[future]
            completed += 1
            
            try:
                is_working = future.result()
                if is_working:
                    working += 1
                    working_channels.append((extinf, url))
                    status = "✓"
                else:
                    status = "✗"
                
                # Show progress every 50 channels
                if completed % 50 == 0 or completed == total:
                    elapsed = time.time() - start_time
                    rate = completed / elapsed if elapsed > 0 else 0
                    remaining = (total - completed) / rate if rate > 0 else 0
                    
                    print(f"Progress: {completed}/{total} ({completed*100//total}%) | "
                          f"Working: {working} | "
                          f"Rate: {rate:.1f}/s | "
                          f"ETA: {remaining:.0f}s")
            
            except Exception as e:
                completed += 1
                print(f"Error testing channel: {e}")
    
    elapsed = time.time() - start_time
    print("=" * 60)
    print(f"Completed in {elapsed:.1f} seconds")
    print(f"Working channels: {working}/{total} ({working*100//total}%)")
    
    return working_channels

def save_m3u(channels, filename):
    """Save channels to M3U file"""
    lines = ["#EXTM3U"]
    
    for extinf, url in channels:
        lines.append(extinf)
        lines.append(url)
    
    content = '\n'.join(lines)
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"\n✓ Verified playlist saved to: {filename}")

def main():
    print("=" * 60)
    print("IPTV Channel Verification Tool")
    print("=" * 60)
    
    # Read input file
    print(f"\nReading {INPUT_FILE}...")
    try:
        with open(INPUT_FILE, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {INPUT_FILE} not found!")
        return
    
    # Parse channels
    channels = parse_m3u(content)
    print(f"Found {len(channels)} channels to verify")
    
    if not channels:
        print("No channels found in file!")
        return
    
    # Verify channels
    working_channels = verify_channels(channels)
    
    if not working_channels:
        print("\n⚠ No working channels found!")
        return
    
    # Save verified channels
    save_m3u(working_channels, OUTPUT_FILE)
    
    print("\n" + "=" * 60)
    print("✓ Verification complete!")
    print(f"Original: {len(channels)} channels")
    print(f"Working: {len(working_channels)} channels")
    print(f"Removed: {len(channels) - len(working_channels)} broken channels")
    print("=" * 60)

if __name__ == "__main__":
    main()
