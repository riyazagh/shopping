// API Types matching server models

export interface SessionRequest {
  cart_id: string
  shopify_domain: string
}

export interface SessionResponse {
  session_id: string
}

export interface MessageRequest {
  message: string
}

export interface HistoryEvent {
  author: string
  role: string | null
  text: string | null
  timestamp: string
}

// Agent response structure (from set_model_response function call)
export interface AgentResponse {
  message: string
  productComponent: ProductComponent | null
  tableComponent: TableComponent | null
  suggestions: {
    type: string
    payload: string[]
  }
}

export interface ProductComponent {
  items: string[]
}

export interface TableComponent {
  headers: string[]
  rows: string[][]
  summary: string
}

export interface Product {
  product_id: string
  title: string
  image_url: string
  price_range: {
    min: string
    max: string
    currency: string
  }
}

// Chat UI types
export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  products?: Product[]
  suggestions?: string[]
}

// Widget configuration
export interface WidgetConfig {
  apiBaseUrl: string
  shopifyDomain?: string
}

