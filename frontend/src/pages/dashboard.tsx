/**
 * Dashboard — main view showing entries, sentiment chart, and open actions.
 */
"use client";
import { useState, useEffect } from "react";
import { useRouter } from "next/router";
import { api, Entry, SentimentPoint } from "@/utils/api";
import { EntryCard } from "@/components/EntryCard";
import { SentimentChart } from "@/components/SentimentChart";
import { Plus, LogOut, Search, BarChart2, CheckSquare } from "lucide-react";

export default function Dashboard() {
  const router = useRouter();
  const [entries, setEntries] = useState<Entry[]>([]);
  const [sentiment, setSentiment] = useState<SentimentPoint[]>([]);
  const [loading, setLoading] = useState(true);
  const [showNew, setShowNew] = useState(false);
  const [searchQ, setSearchQ] = useState("");
  const [searchResults, setSearchResults] = useState<any[]>([]);

  useEffect(() => {
    if (!localStorage.getItem("echolog_token")) {
      router.replace("/login");
      return;
    }
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [eRes, sRes] = await Promise.all([
        api.getEntries(0, 20),
        api.getSentiment(30),
      ]);
      setEntries(eRes.data);
      setSentiment(sRes.data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQ.trim()) return;
    const res = await api.search(searchQ);
    setSearchResults(res.data);
  };

  const logout = () => {
    localStorage.removeItem("echolog_token");
    router.push("/login");
  };

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Navbar */}
      <nav className="bg-white border-b border-slate-200 px-6 py-3 flex items-center justify-between sticky top-0 z-10">
        <h1 className="text-xl font-bold text-slate-800">🎙️ EchoLog</h1>
        <div className="flex items-center gap-3">
          <button
            onClick={() => setShowNew(true)}
            className="flex items-center gap-1.5 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium px-4 py-2 rounded-lg transition-colors"
          >
            <Plus className="w-4 h-4" /> New Entry
          </button>
          <button onClick={logout} className="text-slate-400 hover:text-slate-600">
            <LogOut className="w-5 h-5" />
          </button>
        </div>
      </nav>

      <div className="max-w-6xl mx-auto px-4 py-8 grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left — entries */}
        <div className="lg:col-span-2 space-y-4">
          {/* Search */}
          <form onSubmit={handleSearch} className="flex gap-2">
            <input
              value={searchQ}
              onChange={(e) => setSearchQ(e.target.value)}
              placeholder="Search entries semantically…"
              className="flex-1 border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <button
              type="submit"
              className="bg-slate-100 hover:bg-slate-200 px-3 py-2 rounded-lg"
            >
              <Search className="w-4 h-4 text-slate-600" />
            </button>
          </form>

          {/* Search results */}
          {searchResults.length > 0 && (
            <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
              <h3 className="text-sm font-semibold text-blue-800 mb-2">Search Results</h3>
              <ul className="space-y-1">
                {searchResults.map((r: any) => (
                  <li
                    key={r.id}
                    className="text-sm text-slate-700 hover:text-blue-600 cursor-pointer"
                    onClick={() => router.push(`/entries/${r.id}`)}
                  >
                    {r.title}
                    <span className="text-xs text-slate-400 ml-2">
                      score: {r.score.toFixed(2)}
                    </span>
                  </li>
                ))}
              </ul>
              <button
                onClick={() => setSearchResults([])}
                className="text-xs text-slate-400 mt-2 hover:underline"
              >
                Clear
              </button>
            </div>
          )}

          {/* Entries list */}
          <h2 className="text-sm font-semibold text-slate-500 uppercase tracking-wide">
            Recent Entries
          </h2>
          {loading ? (
            <div className="text-center py-12 text-slate-400">Loading…</div>
          ) : entries.length === 0 ? (
            <div className="text-center py-12 text-slate-400">
              <p className="text-2xl mb-2">📝</p>
              <p>No entries yet. Create your first one!</p>
            </div>
          ) : (
            entries.map((e) => (
              <EntryCard
                key={e.id}
                entry={e}
                onClick={() => router.push(`/entries/${e.id}`)}
              />
            ))
          )}
        </div>

        {/* Right — sidebar */}
        <div className="space-y-6">
          {/* Sentiment chart */}
          <div className="bg-white rounded-xl border border-slate-200 p-5">
            <div className="flex items-center gap-2 mb-4">
              <BarChart2 className="w-4 h-4 text-blue-500" />
              <h3 className="font-semibold text-slate-700 text-sm">Mood Timeline (30d)</h3>
            </div>
            <SentimentChart data={sentiment} />
          </div>

          {/* Quick stats */}
          <div className="bg-white rounded-xl border border-slate-200 p-5">
            <h3 className="font-semibold text-slate-700 text-sm mb-3">Quick Stats</h3>
            <div className="grid grid-cols-2 gap-3">
              <Stat label="Total Entries" value={entries.length} />
              <Stat
                label="Avg Sentiment"
                value={
                  entries.filter((e) => e.sentiment_score != null).length > 0
                    ? (
                        entries.reduce((s, e) => s + (e.sentiment_score ?? 0), 0) /
                        entries.filter((e) => e.sentiment_score != null).length
                      ).toFixed(2)
                    : "—"
                }
              />
              <Stat
                label="Open Actions"
                value={entries.reduce(
                  (s, e) => s + e.action_items.filter((a) => !a.is_completed).length,
                  0
                )}
              />
              <Stat
                label="AI Processed"
                value={entries.filter((e) => e.ai_processed).length}
              />
            </div>
          </div>
        </div>
      </div>

      {/* New Entry Modal */}
      {showNew && (
        <NewEntryModal
          onClose={() => setShowNew(false)}
          onCreated={() => {
            setShowNew(false);
            fetchData();
          }}
        />
      )}
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="bg-slate-50 rounded-lg p-3 text-center">
      <div className="text-lg font-bold text-slate-800">{value}</div>
      <div className="text-xs text-slate-500 mt-0.5">{label}</div>
    </div>
  );
}

function NewEntryModal({
  onClose,
  onCreated,
}: {
  onClose: () => void;
  onCreated: () => void;
}) {
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [type, setType] = useState("note");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      await api.createEntry({ title, content, entry_type: type });
      onCreated();
    } catch (err: any) {
      setError(err.response?.data?.detail ?? "Failed to save");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-2xl">
        <div className="p-6 border-b border-slate-100 flex items-center justify-between">
          <h2 className="font-bold text-slate-800">New Entry</h2>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-600 text-xl">
            ×
          </button>
        </div>
        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Title (e.g. 'Weekly team standup')"
            required
            className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <select
            value={type}
            onChange={(e) => setType(e.target.value)}
            className="border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="note">📝 Note</option>
            <option value="meeting">🤝 Meeting</option>
            <option value="journal">📔 Journal</option>
            <option value="voice">🎙️ Voice</option>
          </select>
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="Paste meeting transcript, notes, or journal entry…"
            required
            rows={10}
            className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
          />
          {error && (
            <div className="text-red-600 text-sm bg-red-50 p-3 rounded-lg">{error}</div>
          )}
          <div className="flex justify-end gap-3">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-sm text-slate-600 hover:bg-slate-100 rounded-lg"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={saving}
              className="px-6 py-2 text-sm bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg disabled:opacity-60"
            >
              {saving ? "Saving…" : "Save & Analyse"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
