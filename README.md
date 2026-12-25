# iptv-english

English-only IPTV playlists built from [iptv-org/iptv](https://github.com/iptv-org/iptv) and [Free-TV/IPTV](https://github.com/Free-TV/IPTV).

Sources: iptv-org `languages/eng.m3u` plus the US, UK, CA, AU, NZ and IE country lists, and the English-speaking groups from Free-TV.

## Playlists

- `english_channels.m3u`: every English channel after filtering
- `verified_channels.m3u`: only streams that responded when checked
- `alphabetical.m3u`, `by_category.m3u`, `by_country.m3u`, `by_country_category.m3u`: the same channels in different sort orders
- `CHANNELS.md`: channel listing

To use one in VLC, Kodi, TiviMate etc., point the player at the raw URL, e.g.
`https://raw.githubusercontent.com/3x3xX3N0N/iptv-english/main/verified_channels.m3u`

## Regenerate

    pip install -r requirements.txt
    python filter_english_channels.py   # download + filter
    python verify_channels.py           # check which streams are live
    python sort_and_filter.py           # build the sorted playlists
    python generate_channel_docs.py     # rebuild CHANNELS.md

Or with Docker: `docker compose up --build`.

`chrome-extension/` holds a small browser extension for the playlists.

Stream links come from the upstream projects and aren't hosted here. Whether a stream works depends on the original provider.
