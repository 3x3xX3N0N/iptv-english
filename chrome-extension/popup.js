// Get the current tab
async function getCurrentTab() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  return tab;
}

// Show status message
function showStatus(message, duration = 2000) {
  const status = document.getElementById('status');
  status.textContent = message;
  status.classList.add('show');
  
  setTimeout(() => {
    status.classList.remove('show');
  }, duration);
}

// Extract domain from URL
function getDomain(url) {
  try {
    const urlObj = new URL(url);
    return urlObj.hostname;
  } catch (e) {
    return null;
  }
}

// Clear all data and refresh
document.getElementById('clearAll').addEventListener('click', async () => {
  try {
    const tab = await getCurrentTab();
    const domain = getDomain(tab.url);
    
    if (!domain) {
      showStatus('❌ Invalid URL');
      return;
    }
    
    showStatus('🔄 Clearing all data...');
    
    // Send message to background script
    chrome.runtime.sendMessage({
      action: 'clearAll',
      url: tab.url,
      tabId: tab.id
    }, (response) => {
      if (response && response.success) {
        showStatus('✅ Cleared & Refreshed!', 1500);
        // Close popup after a short delay
        setTimeout(() => window.close(), 1500);
      } else {
        showStatus('❌ Error occurred', 2000);
      }
    });
    
  } catch (error) {
    console.error('Error:', error);
    showStatus('❌ Error: ' + error.message);
  }
});

// Clear cache only
document.getElementById('clearCache').addEventListener('click', async () => {
  try {
    const tab = await getCurrentTab();
    showStatus('🔄 Clearing cache...');
    
    chrome.runtime.sendMessage({
      action: 'clearCache',
      url: tab.url,
      tabId: tab.id
    }, (response) => {
      if (response && response.success) {
        showStatus('✅ Cache cleared!', 1500);
        setTimeout(() => window.close(), 1500);
      } else {
        showStatus('❌ Error occurred', 2000);
      }
    });
    
  } catch (error) {
    console.error('Error:', error);
    showStatus('❌ Error: ' + error.message);
  }
});

// Clear cookies only
document.getElementById('clearCookies').addEventListener('click', async () => {
  try {
    const tab = await getCurrentTab();
    showStatus('🔄 Clearing cookies...');
    
    chrome.runtime.sendMessage({
      action: 'clearCookies',
      url: tab.url,
      tabId: tab.id
    }, (response) => {
      if (response && response.success) {
        showStatus('✅ Cookies cleared!', 1500);
        setTimeout(() => window.close(), 1500);
      } else {
        showStatus('❌ Error occurred', 2000);
      }
    });
    
  } catch (error) {
    console.error('Error:', error);
    showStatus('❌ Error: ' + error.message);
  }
});
