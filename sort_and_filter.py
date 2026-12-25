"""
Advanced filtering and sorting for IPTV channels
- Filters out non-English language channels
- Multiple sorting options: by country, category, quality
"""

import re
from collections import defaultdict

INPUT_FILE = "verified_channels.m3u"

# Non-English keywords to filter out
NON_ENGLISH_KEYWORDS = [
    # Languages
    'arabic', 'spanish', 'french', 'german', 'italian', 'portuguese', 'russian',
    'chinese', 'japanese', 'korean', 'hindi', 'turkish', 'persian', 'farsi',
    'dutch', 'polish', 'greek', 'hebrew', 'thai', 'vietnamese', 'indonesian',
    'malay', 'filipino', 'tagalog', 'urdu', 'bengali', 'tamil', 'telugu',
    # Country codes/names (non-English speaking)
    'brasil', 'brazil', 'mexico', 'argentina', 'colombia', 'chile', 'peru',
    'venezuela', 'ecuador', 'bolivia', 'france', 'germany', 'italy', 'spain',
    'nederland', 'russia', 'turkey', 'iran', 'saudi', 'egypt', 'morocco',
    'algeria', 'pakistan', 'india', 'bangladesh', 'indonesia', 'malaysia',
    'thailand', 'vietnam', 'philippines', 'japan', 'korea', 'china', 'taiwan',
    'hong kong', 'arabia', 'kurdish', 'albanian', 'serbian', 'croatian',
    'slovenian', 'czech', 'slovak', 'hungarian', 'romanian', 'bulgarian',
    'ukrainian', 'georgian', 'armenian', 'azerbaijani', 'kazakh', 'uzbek',
    # Channel identifiers
    'tv latina', 'telemundo', 'univision', 'tv azteca', 'telefe', 'globo',
    'sbt brasil', 'canal', 'rtl', 'rai', 'france2', 'france3', 'zdf', 'ard',
    'ελλ', 'ελληνικ', # Greek characters
]

# English-speaking countries for grouping
ENGLISH_COUNTRIES = {
    'usa': 'United States',
    'us': 'United States',
    'united states': 'United States',
    'uk': 'United Kingdom',
    'united kingdom': 'United Kingdom',
    'gb': 'United Kingdom',
    'england': 'United Kingdom',
    'scotland': 'United Kingdom',
    'wales': 'United Kingdom',
    'canada': 'Canada',
    'ca': 'Canada',
    'australia': 'Australia',
    'au': 'Australia',
    'new zealand': 'New Zealand',
    'nz': 'New Zealand',
    'ireland': 'Ireland',
    'ie': 'Ireland',
    'international': 'International',
}

# Categories
CATEGORIES = {
    'news': ['news', 'cnn', 'fox news', 'msnbc', 'bbc news', 'sky news', 'abc news', 'cbs news', 'nbc news'],
    'sports': ['sport', 'espn', 'fox sports', 'nfl', 'nba', 'mlb', 'nhl', 'soccer', 'football'],
    'entertainment': ['entertainment', 'movie', 'film', 'comedy', 'drama', 'series'],
    'kids': ['kids', 'children', 'cartoon', 'nick', 'disney', 'pbs kids'],
    'music': ['music', 'mtv', 'vh1', 'vevo'],
    'documentary': ['discovery', 'history', 'national geographic', 'natgeo', 'documentary', 'science'],
    'lifestyle': ['lifestyle', 'food', 'travel', 'hgtv', 'cooking', 'fashion', 'home'],
    'religious': ['religious', 'church', 'god', 'christian', 'gospel', 'prayer'],
    'shopping': ['shopping', 'qvc', 'hsn'],
    'local': ['local', 'tv', 'channel'],
}

def is_likely_english(extinf, url):
    """Determine if a channel is likely English language"""
    text = (extinf + ' ' + url).lower()
    
    # Check for non-English keywords
    for keyword in NON_ENGLISH_KEYWORDS:
        if keyword in text:
            return False
    
    # Check for obvious English indicators
    english_indicators = ['english', 'usa', 'us ', 'uk ', 'canada', 'australia', 'cnn', 'fox', 'nbc', 'abc', 'cbs']
    if any(ind in text for ind in english_indicators):
        return True
    
    # Check for group-title with English country
    group_match = re.search(r'group-title="([^"]+)"', extinf)
    if group_match:
        group = group_match.group(1).lower()
        if any(country in group for country in ENGLISH_COUNTRIES.keys()):
            return True
    
    return True  # Default to including if unsure

def extract_info(extinf, url):
    """Extract channel information"""
    info = {
        'extinf': extinf,
        'url': url,
        'name': '',
        'group': 'Other',
        'country': 'Other',
        'category': 'General',
        'tvg_id': '',
        'logo': '',
    }
    
    # Extract channel name (last part of EXTINF)
    name_match = re.search(r',(.+)$', extinf)
    if name_match:
        info['name'] = name_match.group(1).strip()
    
    # Extract group-title
    group_match = re.search(r'group-title="([^"]+)"', extinf)
    if group_match:
        info['group'] = group_match.group(1)
    
    # Extract tvg-id
    tvg_match = re.search(r'tvg-id="([^"]+)"', extinf)
    if tvg_match:
        info['tvg_id'] = tvg_match.group(1)
    
    # Extract logo
    logo_match = re.search(r'tvg-logo="([^"]+)"', extinf)
    if logo_match:
        info['logo'] = logo_match.group(1)
    
    # Determine country
    text_lower = (info['name'] + ' ' + info['group']).lower()
    for key, country in ENGLISH_COUNTRIES.items():
        if key in text_lower:
            info['country'] = country
            break
    
    # Determine category
    for category, keywords in CATEGORIES.items():
        if any(keyword in text_lower for keyword in keywords):
            info['category'] = category.title()
            break
    
    return info

def save_sorted_playlists(channels):
    """Save channels in multiple sorted formats"""
    
    # 1. Sort by Country then Category
    by_country_category = defaultdict(lambda: defaultdict(list))
    for ch in channels:
        by_country_category[ch['country']][ch['category']].append(ch)
    
    print("\n📍 Saving by Country → Category...")
    content = ["#EXTM3U"]
    
    # Sort countries with United States first
    countries = sorted(by_country_category.keys())
    if 'United States' in countries:
        countries.remove('United States')
        countries = ['United States'] + countries
    
    for country in countries:
        # Add country comment
        content.append(f"#EXTINF:-1 group-title=\"{country}\",━━━━━ {country.upper()} ━━━━━")
        content.append("")
        
        for category in sorted(by_country_category[country].keys()):
            # Add category comment within country
            content.append(f"#EXTINF:-1 group-title=\"{country}\",─── {category} ───")
            content.append("")
            
            for ch in sorted(by_country_category[country][category], key=lambda x: x['name'].lower()):
                content.append(ch['extinf'])
                content.append(ch['url'])
    
    with open('by_country_category.m3u', 'w', encoding='utf-8') as f:
        f.write('\n'.join(content))
    print(f"  ✓ by_country_category.m3u - {len(channels)} channels grouped by country → category")
    
    # Print breakdown
    for country in sorted(by_country_category.keys()):
        total = sum(len(channels) for channels in by_country_category[country].values())
        print(f"    - {country}: {total} channels")
        for category in sorted(by_country_category[country].keys()):
            print(f"        • {category}: {len(by_country_category[country][category])}")
    
    # 2. Sort by Country only
    by_country = defaultdict(list)
    for ch in channels:
        by_country[ch['country']].append(ch)
    
    print("\n📍 Saving by Country...")
    content = ["#EXTM3U"]
    for country in sorted(by_country.keys()):
        for ch in sorted(by_country[country], key=lambda x: x['name'].lower()):
            content.append(ch['extinf'])
            content.append(ch['url'])
    
    with open('by_country.m3u', 'w', encoding='utf-8') as f:
        f.write('\n'.join(content))
    print(f"  ✓ by_country.m3u - {len(channels)} channels grouped by country")
    
    # 2. Sort by Category
    by_category = defaultdict(list)
    for ch in channels:
        by_category[ch['category']].append(ch)
    
    print("\n📂 Saving by Category...")
    content = ["#EXTM3U"]
    for category in sorted(by_category.keys()):
        for ch in sorted(by_category[category], key=lambda x: x['name'].lower()):
            content.append(ch['extinf'])
            content.append(ch['url'])
    
    with open('by_category.m3u', 'w', encoding='utf-8') as f:
        f.write('\n'.join(content))
    print(f"  ✓ by_category.m3u - {len(channels)} channels grouped by category")
    
    # Print category breakdown
    for category in sorted(by_category.keys()):
        print(f"    - {category}: {len(by_category[category])} channels")
    
    # 3. Sort alphabetically by name
    print("\n🔤 Saving alphabetically...")
    content = ["#EXTM3U"]
    for ch in sorted(channels, key=lambda x: x['name'].lower()):
        content.append(ch['extinf'])
        content.append(ch['url'])
    
    with open('alphabetical.m3u', 'w', encoding='utf-8') as f:
        f.write('\n'.join(content))
    print(f"  ✓ alphabetical.m3u - {len(channels)} channels sorted A-Z")

def main():
    print("=" * 60)
    print("Advanced IPTV Filter & Sort")
    print("=" * 60)
    
    # Read input
    print(f"\n📖 Reading {INPUT_FILE}...")
    try:
        with open(INPUT_FILE, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {INPUT_FILE} not found!")
        return
    
    # Parse channels
    lines = content.split('\n')
    all_channels = []
    current_extinf = None
    
    for line in lines:
        line = line.strip()
        if line.startswith('#EXTINF'):
            current_extinf = line
        elif current_extinf and line and not line.startswith('#'):
            all_channels.append((current_extinf, line))
            current_extinf = None
    
    print(f"Found {len(all_channels)} channels")
    
    # Filter for English only
    print("\n🔍 Filtering for English-only content...")
    english_channels = []
    filtered_out = []
    
    for extinf, url in all_channels:
        if is_likely_english(extinf, url):
            info = extract_info(extinf, url)
            english_channels.append(info)
        else:
            filtered_out.append(extinf)
    
    print(f"  ✓ Kept: {len(english_channels)} English channels")
    print(f"  ✗ Filtered out: {len(filtered_out)} non-English channels")
    
    if filtered_out[:5]:
        print("\n  Sample of filtered channels:")
        for ext in filtered_out[:5]:
            name = re.search(r',(.+)$', ext)
            if name:
                print(f"    - {name.group(1).strip()}")
    
    if not english_channels:
        print("\n⚠ No English channels found!")
        return
    
    # Save sorted playlists
    save_sorted_playlists(english_channels)
    
    print("\n" + "=" * 60)
    print("✓ Complete! Created 4 sorted playlists:")
    print("  1. by_country_category.m3u - Grouped by country then category")
    print("  2. by_country.m3u - Grouped by country only")
    print("  3. by_category.m3u - Grouped by content type")
    print("  4. alphabetical.m3u - Sorted A-Z by name")
    print("=" * 60)

if __name__ == "__main__":
    main()
