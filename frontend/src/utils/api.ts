/**
 * Axios API client with automatic JWT token injection.
 */
import axios, { AxiosInstance } from "axios";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export const apiClient: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
});

// Inject token on every request
apiClient.interceptors.request.use((config) => {
  const token =
    typeof window !== "undefined" ? localStorage.getItem("echolog_token") : null;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Redirect to login on 401
apiClient.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401 && typeof window !== "undefined") {
      localStorage.removeItem("echolog_token");
      window.location.href = "/login";
    }
    return Promise.reject(err);
  }
);

// ------- API helper functions -------

export interface Entry {
  id: string;
  title: string;
  content: string;
  entry_type: "meeting" | "journal" | "note" | "voice";
  summary?: string;
  key_topics?: string[];
  participants?: string[];
  sentiment_score?: number;
  sentiment_label?: string;
  ai_processed: boolean;
  action_items: ActionItem[];
  created_at: string;
  updated_at: string;
}

export interface ActionItem {
  id: string;
  text: string;
  assignee?: string;
  due_date?: string;
  is_completed: boolean;
}

export interface SentimentPoint {
  date: string;
  avg_score: number;
  entry_count: number;
  label: string;
}

export const api = {
  // Auth
  login: (email: string, password: string) =>
    apiClient.post<{ access_token: string }>("/api/auth/login", null, {
      params: { username: email, password },
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    }),
  register: (email: string, password: string, display_name?: string) =>
    apiClient.post("/api/auth/register", { email, password, display_name }),

  // Entries
  getEntries: (offset = 0, limit = 20) =>
    apiClient.get<Entry[]>("/api/entries", { params: { offset, limit } }),
  createEntry: (data: { title: string; content: string; entry_type: string }) =>
    apiClient.post<Entry>("/api/entries", data),
  getEntry: (id: string) => apiClient.get<Entry>(`/api/entries/${id}`),
  deleteEntry: (id: string) => apiClient.delete(`/api/entries/${id}`),

  // Search
  search: (query: string) =>
    apiClient.post("/api/search", { query, limit: 10 }),

  // Insights
  getSentiment: (days = 30) =>
    apiClient.get<SentimentPoint[]>("/api/insights/sentiment", { params: { days } }),
  getActions: (completed = false) =>
    apiClient.get<ActionItem[]>("/api/insights/actions", { params: { completed } }),
  completeAction: (id: string) =>
    apiClient.patch(`/api/insights/actions/${id}/complete`),

  // Digest
  getDigest: () => apiClient.get("/api/digest/preview"),
};
