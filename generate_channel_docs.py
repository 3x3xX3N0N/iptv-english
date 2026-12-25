"""
Generate a markdown documentation file listing all channels
"""

from collections import defaultdict
import re

INPUT_FILE = "verified_channels.m3u"

# Same filtering setup as sort_and_filter.py
NON_ENGLISH_KEYWORDS = [
    'arabic', 'spanish', 'french', 'german', 'italian', 'portuguese', 'russian',
    'chinese', 'japanese', 'korean', 'hindi', 'turkish', 'persian', 'farsi',
    'dutch', 'polish', 'greek', 'hebrew', 'thai', 'vietnamese', 'indonesian',
    'malay', 'filipino', 'tagalog', 'urdu', 'bengali', 'tamil', 'telugu',
    'brasil', 'brazil', 'mexico', 'argentina', 'colombia', 'chile', 'peru',
    'venezuela', 'ecuador', 'bolivia', 'france', 'germany', 'italy', 'spain',
    'nederland', 'russia', 'turkey', 'iran', 'saudi', 'egypt', 'morocco',
    'algeria', 'pakistan', 'india', 'bangladesh', 'indonesia', 'malaysia',
    'thailand', 'vietnam', 'philippines', 'japan', 'korea', 'china', 'taiwan',
    'hong kong', 'arabia', 'kurdish', 'albanian', 'serbian', 'croatian',
    'slovenian', 'czech', 'slovak', 'hungarian', 'romanian', 'bulgarian',
    'ukrainian', 'georgian', 'armenian', 'azerbaijani', 'kazakh', 'uzbek',
    'tv latina', 'telemundo', 'univision', 'tv azteca', 'telefe', 'globo',
    'sbt brasil', 'canal', 'rtl', 'rai', 'france2', 'france3', 'zdf', 'ard',
    'ελλ', 'ελληνικ',
]

ENGLISH_COUNTRIES = {
    'usa': 'United States', 'us': 'United States', 'united states': 'United States',
    'uk': 'United Kingdom', 'united kingdom': 'United Kingdom', 'gb': 'United Kingdom',
    'england': 'United Kingdom', 'scotland': 'United Kingdom', 'wales': 'United Kingdom',
    'canada': 'Canada', 'ca': 'Canada',
    'australia': 'Australia', 'au': 'Australia',
    'new zealand': 'New Zealand', 'nz': 'New Zealand',
    'ireland': 'Ireland', 'ie': 'Ireland',
    'international': 'International',
}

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
    text = (extinf + ' ' + url).lower()
    for keyword in NON_ENGLISH_KEYWORDS:
        if keyword in text:
            return False
    english_indicators = ['english', 'usa', 'us ', 'uk ', 'canada', 'australia', 'cnn', 'fox', 'nbc', 'abc', 'cbs']
    if any(ind in text for ind in english_indicators):
        return True
    group_match = re.search(r'group-title="([^"]+)"', extinf)
    if group_match:
        group = group_match.group(1).lower()
        if any(country in group for country in ENGLISH_COUNTRIES.keys()):
            return True
    return True

def extract_info(extinf, url):
    info = {
        'name': '',
        'group': 'Other',
        'country': 'Other',
        'category': 'General',
        'logo': '',
    }
    
    name_match = re.search(r',(.+)$', extinf)
    if name_match:
        info['name'] = name_match.group(1).strip()
    
    group_match = re.search(r'group-title="([^"]+)"', extinf)
    if group_match:
        info['group'] = group_match.group(1)
    
    logo_match = re.search(r'tvg-logo="([^"]+)"', extinf)
    if logo_match:
        info['logo'] = logo_match.group(1)
    
    text_lower = (info['name'] + ' ' + info['group']).lower()
    for key, country in ENGLISH_COUNTRIES.items():
        if key in text_lower:
            info['country'] = country
            break
    
    for category, keywords in CATEGORIES.items():
        if any(keyword in text_lower for keyword in keywords):
            info['category'] = category.title()
            break
    
    return info

def main():
    print("Generating channel documentation...")
    
    # Read and parse
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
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
    
    # Filter English
    english_channels = []
    for extinf, url in all_channels:
        if is_likely_english(extinf, url):
            info = extract_info(extinf, url)
            english_channels.append(info)
    
    # Organize by country then category
    by_country_category = defaultdict(lambda: defaultdict(list))
    for ch in english_channels:
        by_country_category[ch['country']][ch['category']].append(ch)
    
    # Generate markdown
    md_lines = []
    md_lines.append("# English IPTV Channels Directory")
    md_lines.append("")
    md_lines.append(f"**Total Channels:** {len(english_channels)}")
    md_lines.append("")
    md_lines.append("Generated from verified working channels only.")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")
    
    # Table of contents
    md_lines.append("## Table of Contents")
    md_lines.append("")
    
    countries = sorted(by_country_category.keys())
    if 'United States' in countries:
        countries.remove('United States')
        countries = ['United States'] + countries
    
    for country in countries:
        total = sum(len(channels) for channels in by_country_category[country].values())
        anchor = country.lower().replace(' ', '-')
        md_lines.append(f"- [{country}](#{anchor}) ({total} channels)")
    
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")
    
    # Detailed listings
    for country in countries:
        total = sum(len(channels) for channels in by_country_category[country].values())
        md_lines.append(f"## {country}")
        md_lines.append("")
        md_lines.append(f"**Total:** {total} channels")
        md_lines.append("")
        
        for category in sorted(by_country_category[country].keys()):
            channels = sorted(by_country_category[country][category], key=lambda x: x['name'].lower())
            md_lines.append(f"### {category}")
            md_lines.append("")
            md_lines.append(f"*{len(channels)} channels*")
            md_lines.append("")
            
            for ch in channels:
                if ch['logo']:
                    md_lines.append(f"- **{ch['name']}**")
                else:
                    md_lines.append(f"- {ch['name']}")
            
            md_lines.append("")
        
        md_lines.append("---")
        md_lines.append("")
    
    # Summary statistics
    md_lines.append("## Summary Statistics")
    md_lines.append("")
    md_lines.append("### By Country")
    md_lines.append("")
    md_lines.append("| Country | Channels |")
    md_lines.append("|---------|----------|")
    for country in countries:
        total = sum(len(channels) for channels in by_country_category[country].values())
        md_lines.append(f"| {country} | {total} |")
    
    md_lines.append("")
    md_lines.append("### By Category")
    md_lines.append("")
    
    by_category = defaultdict(int)
    for country_cats in by_country_category.values():
        for category, channels in country_cats.items():
            by_category[category] += len(channels)
    
    md_lines.append("| Category | Channels |")
    md_lines.append("|----------|----------|")
    for category in sorted(by_category.keys()):
        md_lines.append(f"| {category} | {by_category[category]} |")
    
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")
    md_lines.append("*Documentation generated automatically from verified IPTV sources*")
    
    # Write file
    output_file = "CHANNELS.md"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(md_lines))
    
    print(f"✓ Channel documentation saved to: {output_file}")
    print(f"  - {len(english_channels)} channels documented")
    print(f"  - {len(countries)} countries")
    print(f"  - {len(by_category)} categories")

if __name__ == "__main__":
    main()
