# Hard Refresh & Clear - Chrome Extension

A powerful Chrome extension that clears cache, cookies, and performs a hard refresh for the current page with one click.

## Features

- 🚀 **Clear All & Hard Refresh**: Removes cache, cookies, local storage, indexed DB, service workers, and performs a hard refresh - all with one click
- 🗑️ **Clear Cache Only**: Clears only the cache and cache storage for the current page
- 🍪 **Clear Cookies Only**: Clears only cookies for the current domain
- 🎨 Beautiful gradient UI with smooth animations
- ⚡ Fast and efficient - only clears data for the current page/domain

## Installation

1. Open Chrome and navigate to `chrome://extensions/`
2. Enable "Developer mode" by toggling the switch in the top right corner
3. Click "Load unpacked"
4. Select the `chrome-extension` folder containing this extension
5. The extension icon should appear in your Chrome toolbar

## Usage

1. Navigate to any webpage you want to refresh and clear
2. Click the extension icon in the Chrome toolbar
3. Choose one of the options:
   - **CLEAR ALL & HARD REFRESH**: The nuclear option - clears everything
   - **Clear Cache Only**: Keeps cookies but clears cached files
   - **Clear Cookies Only**: Keeps cache but clears cookies

## What Gets Cleared

### Clear All & Hard Refresh
- Browser cache
- Cache storage (Service Worker caches)
- Cookies (all for the domain)
- Local storage
- Session storage
- IndexedDB
- Web SQL
- File systems
- Service workers

### Clear Cache Only
- Browser cache
- Cache storage

### Clear Cookies Only
- All cookies for the current domain
- Includes www and non-www variations

## Permissions

The extension requires these permissions:
- `browsingData`: To clear cache and storage
- `cookies`: To clear cookies
- `tabs`: To access the current tab URL
- `activeTab`: To reload the current tab
- `storage`: For potential future settings
- `<all_urls>`: To clear data for any website

## Notes

- The extension only affects the current page/domain you're viewing
- After clearing, the page will automatically refresh
- The popup will close automatically after the operation completes
- All operations are performed locally in your browser

## Icons

This extension needs icons to be fully functional. You can:
1. Create your own icons (16x16, 48x48, 128x128 pixels)
2. Use a free icon generator online
3. Name them: `icon16.png`, `icon48.png`, `icon128.png`

Or use placeholder icons temporarily until you add proper ones.

## Troubleshooting

**Extension doesn't work on some pages:**
- Chrome extensions can't run on chrome:// pages or the Chrome Web Store
- Some pages may have security restrictions

**Data still appears after clearing:**
- Some websites cache data on their servers
- Try clearing multiple times if needed
- Check if the site uses service workers (they can cache aggressively)

## Privacy

This extension:
- ✅ Works entirely locally in your browser
- ✅ Does NOT collect or transmit any data
- ✅ Does NOT track your browsing
- ✅ Only operates when you click the button
- ✅ Only affects the current page you're viewing

## License

Free to use and modify.
