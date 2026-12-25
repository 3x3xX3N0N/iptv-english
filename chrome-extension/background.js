// Helper to get domain from URL
function getDomain(url) {
  try {
    const urlObj = new URL(url);
    return urlObj.hostname;
  } catch (e) {
    return null;
  }
}

// Helper to get origin from URL
function getOrigin(url) {
  try {
    const urlObj = new URL(url);
    return urlObj.origin;
  } catch (e) {
    return null;
  }
}

// Clear all cookies for a specific domain
async function clearCookiesForDomain(url) {
  const domain = getDomain(url);
  if (!domain) return;
  
  // Get all cookies for this domain
  const cookies = await chrome.cookies.getAll({ domain: domain });
  
  // Delete each cookie
  for (const cookie of cookies) {
    const protocol = cookie.secure ? 'https:' : 'http:';
    const cookieUrl = `${protocol}//${cookie.domain}${cookie.path}`;
    
    await chrome.cookies.remove({
      url: cookieUrl,
      name: cookie.name,
      storeId: cookie.storeId
    });
  }
  
  // Also try with www prefix if not already there
  if (!domain.startsWith('www.')) {
    const wwwCookies = await chrome.cookies.getAll({ domain: 'www.' + domain });
    for (const cookie of wwwCookies) {
      const protocol = cookie.secure ? 'https:' : 'http:';
      const cookieUrl = `${protocol}//${cookie.domain}${cookie.path}`;
      
      await chrome.cookies.remove({
        url: cookieUrl,
        name: cookie.name,
        storeId: cookie.storeId
      });
    }
  }
  
  // Try without www if it has www
  if (domain.startsWith('www.')) {
    const nonWwwDomain = domain.substring(4);
    const nonWwwCookies = await chrome.cookies.getAll({ domain: nonWwwDomain });
    for (const cookie of nonWwwCookies) {
      const protocol = cookie.secure ? 'https:' : 'http:';
      const cookieUrl = `${protocol}//${cookie.domain}${cookie.path}`;
      
      await chrome.cookies.remove({
        url: cookieUrl,
        name: cookie.name,
        storeId: cookie.storeId
      });
    }
  }
}

// Perform hard refresh with cache bypass
async function hardRefresh(tabId) {
  await chrome.tabs.reload(tabId, { bypassCache: true });
}

// Handle messages from popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  (async () => {
    try {
      const origin = getOrigin(request.url);
      
      if (request.action === 'clearAll') {
        // Clear cache for the specific origin
        await chrome.browsingData.removeCache({
          origins: [origin]
        });
        
        // Clear cookies for the domain
        await clearCookiesForDomain(request.url);
        
        // Clear local storage, indexed DB, service workers, etc. for the origin
        await chrome.browsingData.remove(
          { origins: [origin] },
          {
            cacheStorage: true,
            cookies: true,
            fileSystems: true,
            indexedDB: true,
            localStorage: true,
            serviceWorkers: true,
            webSQL: true
          }
        );
        
        // Perform hard refresh
        await hardRefresh(request.tabId);
        
        sendResponse({ success: true });
        
      } else if (request.action === 'clearCache') {
        // Clear cache for the specific origin
        await chrome.browsingData.removeCache({
          origins: [origin]
        });
        
        // Also clear cache storage
        await chrome.browsingData.remove(
          { origins: [origin] },
          { cacheStorage: true }
        );
        
        // Perform hard refresh
        await hardRefresh(request.tabId);
        
        sendResponse({ success: true });
        
      } else if (request.action === 'clearCookies') {
        // Clear cookies for the domain
        await clearCookiesForDomain(request.url);
        
        // Also use browsingData API to ensure all cookies are cleared
        await chrome.browsingData.remove(
          { origins: [origin] },
          { cookies: true }
        );
        
        // Perform hard refresh
        await hardRefresh(request.tabId);
        
        sendResponse({ success: true });
      }
      
    } catch (error) {
      console.error('Error in background script:', error);
      sendResponse({ success: false, error: error.message });
    }
  })();
  
  // Return true to indicate we'll respond asynchronously
  return true;
});
