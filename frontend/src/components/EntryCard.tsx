/**
 * EntryCard — compact summary card for a journal/meeting entry.
 */
"use client";

import { formatDistanceToNow, parseISO } from "date-fns";
import { FileText, Users, Tag, CheckSquare } from "lucide-react";
import clsx from "clsx";
import type { Entry } from "@/utils/api";

interface Props {
  entry: Entry;
  onClick?: () => void;
}

const SENTIMENT_COLORS: Record<string, string> = {
  very_positive: "bg-green-100 text-green-800",
  positive: "bg-emerald-100 text-emerald-800",
  neutral: "bg-slate-100 text-slate-600",
  negative: "bg-orange-100 text-orange-800",
  very_negative: "bg-red-100 text-red-800",
};

const SENTIMENT_LABELS: Record<string, string> = {
  very_positive: "😄 Very positive",
  positive: "🙂 Positive",
  neutral: "😐 Neutral",
  negative: "😕 Negative",
  very_negative: "😞 Very negative",
};

const TYPE_COLORS: Record<string, string> = {
  meeting: "bg-blue-100 text-blue-700",
  journal: "bg-purple-100 text-purple-700",
  note: "bg-yellow-100 text-yellow-700",
  voice: "bg-pink-100 text-pink-700",
};

export function EntryCard({ entry, onClick }: Props) {
  const openActions = entry.action_items.filter((a) => !a.is_completed).length;

  return (
    <div
      className={clsx(
        "bg-white rounded-xl border border-slate-200 p-4 hover:border-blue-300 hover:shadow-sm",
        "transition-all cursor-pointer"
      )}
      onClick={onClick}
    >
      {/* Header */}
      <div className="flex items-start justify-between gap-2 mb-2">
        <h3 className="font-semibold text-slate-800 text-sm leading-snug line-clamp-2">
          {entry.title}
        </h3>
        <span
          className={clsx(
            "text-xs px-2 py-0.5 rounded-full font-medium whitespace-nowrap",
            TYPE_COLORS[entry.entry_type] ?? "bg-slate-100 text-slate-600"
          )}
        >
          {entry.entry_type}
        </span>
      </div>

      {/* Summary */}
      {entry.summary && (
        <p className="text-xs text-slate-500 mb-3 line-clamp-2">{entry.summary}</p>
      )}

      {/* Meta row */}
      <div className="flex flex-wrap gap-3 text-xs text-slate-500">
        {entry.participants && entry.participants.length > 0 && (
          <span className="flex items-center gap-1">
            <Users className="w-3 h-3" />
            {entry.participants.slice(0, 2).join(", ")}
            {entry.participants.length > 2 && ` +${entry.participants.length - 2}`}
          </span>
        )}
        {entry.key_topics && entry.key_topics.length > 0 && (
          <span className="flex items-center gap-1">
            <Tag className="w-3 h-3" />
            {entry.key_topics.slice(0, 2).join(", ")}
          </span>
        )}
        {openActions > 0 && (
          <span className="flex items-center gap-1 text-blue-600 font-medium">
            <CheckSquare className="w-3 h-3" />
            {openActions} action{openActions !== 1 ? "s" : ""}
          </span>
        )}
      </div>

      {/* Footer */}
      <div className="flex items-center justify-between mt-3 pt-3 border-t border-slate-100">
        <span className="text-xs text-slate-400">
          {formatDistanceToNow(parseISO(entry.created_at), { addSuffix: true })}
        </span>
        {entry.sentiment_label && (
          <span
            className={clsx(
              "text-xs px-2 py-0.5 rounded-full",
              SENTIMENT_COLORS[entry.sentiment_label] ?? "bg-slate-100"
            )}
          >
            {SENTIMENT_LABELS[entry.sentiment_label] ?? entry.sentiment_label}
          </span>
        )}
        {!entry.ai_processed && (
          <span className="text-xs text-amber-500 font-medium animate-pulse">
            ⚙️ Processing…
          </span>
        )}
      </div>
    </div>
  );
}
