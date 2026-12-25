"""
Filter IPTV playlist to English channels only
Downloads playlists from Free-TV and iptv-org, filters for English-speaking countries
"""

import urllib.request
import re

# Free-TV IPTV playlist
FREE_TV_PLAYLIST_URL = "https://raw.githubusercontent.com/Free-TV/IPTV/master/playlist.m3u8"

# iptv-org playlists - by language and countries
IPTV_ORG_PLAYLISTS = [
    "https://iptv-org.github.io/iptv/languages/eng.m3u",  # English language channels
    "https://iptv-org.github.io/iptv/countries/us.m3u",   # United States
    "https://iptv-org.github.io/iptv/countries/uk.m3u",   # United Kingdom
    "https://iptv-org.github.io/iptv/countries/ca.m3u",   # Canada
    "https://iptv-org.github.io/iptv/countries/au.m3u",   # Australia
    "https://iptv-org.github.io/iptv/countries/nz.m3u",   # New Zealand
    "https://iptv-org.github.io/iptv/countries/ie.m3u",   # Ireland
]

# English-speaking countries/groups to include from Free-TV
ENGLISH_GROUPS = [
    "USA",
    "United Kingdom",
    "UK", 
    "Canada",
    "Ireland",
    "Australia",
    "New Zealand",
    "International"  # Often includes English content
]

def download_playlist(url):
    """Download the M3U playlist from URL"""
    print(f"Downloading playlist from {url}...")
    try:
        with urllib.request.urlopen(url) as response:
            content = response.read().decode('utf-8')
        print("Playlist downloaded successfully!")
        return content
    except Exception as e:
        print(f"Error downloading playlist: {e}")
        return None

def filter_english_channels(content):
    """Filter M3U playlist to keep only English channels"""
    lines = content.split('\n')
    filtered_lines = []
    current_group = None
    include_next = False
    
    # Add M3U header
    if lines and lines[0].startswith('#EXTM3U'):
        filtered_lines.append(lines[0])
    
    for i, line in enumerate(lines):
        # Check for group title in #EXTINF line
        if line.startswith('#EXTINF'):
            # Extract group-title if present
            group_match = re.search(r'group-title="([^"]+)"', line)
            if group_match:
                current_group = group_match.group(1)
                # Check if this group is in our English list
                include_next = any(eng_group.lower() in current_group.lower() 
                                 for eng_group in ENGLISH_GROUPS)
                
                if include_next:
                    filtered_lines.append(line)
            else:
                # No group title, skip
                include_next = False
        
        # Include URL line if previous #EXTINF was for English channel
        elif include_next and line.strip() and not line.startswith('#'):
            filtered_lines.append(line)
            include_next = False
        
        # Include other header lines
        elif line.startswith('#') and not line.startswith('#EXTINF'):
            if line.startswith('#EXTM3U'):
                continue  # Already added
            filtered_lines.append(line)
    
    return '\n'.join(filtered_lines)

def save_playlist(content, filename="english_channels.m3u"):
    """Save filtered playlist to file"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"\nFiltered playlist saved to: {filename}")
        return True
    except Exception as e:
        print(f"Error saving playlist: {e}")
        return False

def count_channels(content):
    """Count number of channels in playlist"""
    return content.count('#EXTINF')

def merge_playlists(playlists_content):
    """Merge multiple M3U playlists, removing duplicates based on URL"""
    all_lines = []
    seen_urls = set()
    pending_extinf = None
    
    # Add header
    all_lines.append("#EXTM3U")
    
    for content in playlists_content:
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            
            # Skip empty lines and duplicate headers
            if not line or line == "#EXTM3U":
                continue
            
            # If it's an EXTINF line, store it temporarily
            if line.startswith('#EXTINF'):
                pending_extinf = line
            
            # If it's a URL and we have a pending EXTINF
            elif pending_extinf and not line.startswith('#'):
                # Check if we've already seen this URL
                if line not in seen_urls:
                    seen_urls.add(line)
                    all_lines.append(pending_extinf)
                    all_lines.append(line)
                pending_extinf = None
            
            # Other comment lines (pass through if no pending EXTINF)
            elif line.startswith('#') and not pending_extinf:
                all_lines.append(line)
    
    return '\n'.join(all_lines)

def main():
    all_playlists = []
    
    # Download Free-TV playlist
    print("=" * 60)
    print("Downloading from Free-TV/IPTV...")
    print("=" * 60)
    free_tv_content = download_playlist(FREE_TV_PLAYLIST_URL)
    
    if free_tv_content:
        original_count = count_channels(free_tv_content)
        print(f"Original Free-TV playlist contains {original_count} channels")
        
        # Filter for English channels
        print("Filtering for English channels...")
        filtered_content = filter_english_channels(free_tv_content)
        filtered_count = count_channels(filtered_content)
        print(f"Filtered to {filtered_count} English channels from Free-TV")
        all_playlists.append(filtered_content)
    else:
        print("⚠ Failed to download Free-TV playlist")
    
    # Download iptv-org playlists
    print("\n" + "=" * 60)
    print("Downloading from iptv-org/iptv...")
    print("=" * 60)
    
    for i, url in enumerate(IPTV_ORG_PLAYLISTS, 1):
        playlist_name = url.split('/')[-1].replace('.m3u', '')
        print(f"\n[{i}/{len(IPTV_ORG_PLAYLISTS)}] Downloading {playlist_name}...")
        
        content = download_playlist(url)
        if content:
            channel_count = count_channels(content)
            print(f"  ✓ Got {channel_count} channels from {playlist_name}")
            all_playlists.append(content)
        else:
            print(f"  ✗ Failed to download {playlist_name}")
    
    # Merge all playlists
    print("\n" + "=" * 60)
    print("Merging playlists and removing duplicates...")
    print("=" * 60)
    
    if not all_playlists:
        print("⚠ No playlists were downloaded successfully")
        return
    
    merged_content = merge_playlists(all_playlists)
    total_channels = count_channels(merged_content)
    
    print(f"\n✓ Total unique channels: {total_channels}")
    
    # Save to file
    save_playlist(merged_content)
    
    print("\n" + "=" * 60)
    print("✓ Done! You can now use 'english_channels.m3u' in your IPTV player")
    print("=" * 60)

if __name__ == "__main__":
    main()
