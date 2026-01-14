import { render } from 'preact'
import { App } from './app'
import './index.css'
import type { WidgetConfig } from './types'

// Global configuration interface
declare global {
  interface Window {
    SyntraChatConfig?: Partial<WidgetConfig>
  }
}

function mountWidget() {
  // Create container if it doesn't exist
  let container = document.getElementById('syntra-chat-root')
  if (!container) {
    container = document.createElement('div')
    container.id = 'syntra-chat-root'
    document.body.appendChild(container)
  }

  // Get configuration from global or defaults
  const config: WidgetConfig = {
    apiBaseUrl: window.SyntraChatConfig?.apiBaseUrl || 'http://localhost:8000',
    shopifyDomain: window.SyntraChatConfig?.shopifyDomain || window.location.origin,
  }

  render(<App config={config} />, container)
}

// Auto-mount when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', mountWidget)
} else {
  mountWidget()
}

// Export for manual mounting
export { mountWidget }
