export interface ChatMessage {
  id: string;
  type: 'user' | 'bot';
  message: string;
  timestamp: Date;
  intent?: string;
  metadata?: MessageMetadata;
  products?: Product[];
  concerns?: string[];
  sponsoredProduct?: SponsoredProduct;
}

export interface Product {
  name: string;
  brand: string;
  price: string;
  use_case: string;
  key_benefit?: string;
  why_recommended?: string;
  relevance_score?: number;
}

export interface MessageMetadata {
  intent: string;
  products_suggested: boolean;
  rag_used: boolean;
  response_type: string;
  query_understood?: boolean;
}

export interface ChatRequest {
  message: string;
  session_id?: string;
}

export interface ChatResponse {
  response?: string;
  reply?: string;
  intent?: string;
  products?: Product[];
  metadata?: MessageMetadata;
  concerns?: string[];
  sponsored_product?: SponsoredProduct;
}

export interface DebugLog {
  timestamp: Date;
  type: 'info' | 'error' | 'request' | 'response';
  message: string;
  data?: any;
}

export interface SponsoredProduct {
  product_id: string;
  name: string;
  brand: string;
  description: string;
  price: string;
  discount_code?: string;
  image_url?: string;
  disclosure?: string;
}

export interface SystemStats {
  djangoStatus: 'online' | 'offline';
  fastApiStatus: 'online' | 'offline';
  totalMessages: number;
  beautyAdviceCount: number;
  appSupportCount: number;
  outOfScopeCount: number;
}
