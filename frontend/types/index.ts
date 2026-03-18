export interface StockPrice {
  symbol: string;
  name: string;
  price: number | null;
  currency: string;
  error?: string;
}

export interface MessageResponse {
  type: "message";
  thread_id: string;
  content: string;
}

export interface InterruptResponse {
  type: "interrupt";
  thread_id: string;
  question: string;
  meta: {
    symbol?: string;
    quantity?: number;
    price_per_share?: number;
    total?: number;
  };
}

export type AgentResponse = MessageResponse | InterruptResponse;

export type MessageRole = "user" | "assistant" | "system";

export interface ChatMessage {
  id: string;
  role: MessageRole;
  content: string;
  timestamp: Date;
}
