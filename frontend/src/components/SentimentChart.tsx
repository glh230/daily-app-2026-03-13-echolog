/**
 * SentimentChart — renders a mood timeline using Recharts.
 * Colour-codes the line based on positivity/negativity.
 */
"use client";

import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, ReferenceLine,
} from "recharts";
import { format, parseISO } from "date-fns";
import type { SentimentPoint } from "@/utils/api";

interface Props {
  data: SentimentPoint[];
}

const sentimentColor = (score: number): string => {
  if (score >= 0.3) return "#22c55e";   // green
  if (score >= 0) return "#94a3b8";     // slate
  if (score >= -0.3) return "#fb923c";  // orange
  return "#ef4444";                      // red
};

const CustomDot = (props: any) => {
  const { cx, cy, payload } = props;
  const color = sentimentColor(payload.avg_score);
  return <circle cx={cx} cy={cy} r={4} fill={color} stroke="white" strokeWidth={2} />;
};

export function SentimentChart({ data }: Props) {
  if (!data.length) {
    return (
      <div className="flex items-center justify-center h-48 text-slate-400 text-sm">
        No sentiment data yet. Create some entries to see your mood timeline.
      </div>
    );
  }

  const formatted = data.map((d) => ({
    ...d,
    dateLabel: format(parseISO(d.date), "MMM d"),
  }));

  return (
    <ResponsiveContainer width="100%" height={220}>
      <LineChart data={formatted} margin={{ top: 8, right: 16, left: -20, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
        <XAxis dataKey="dateLabel" tick={{ fontSize: 11 }} tickLine={false} />
        <YAxis domain={[-1, 1]} tickCount={5} tick={{ fontSize: 11 }} tickLine={false} />
        <Tooltip
          formatter={(v: number) => [v.toFixed(2), "Sentiment"]}
          labelStyle={{ fontWeight: 600 }}
        />
        <ReferenceLine y={0} stroke="#94a3b8" strokeDasharray="4 2" />
        <Line
          type="monotone"
          dataKey="avg_score"
          stroke="#3b82f6"
          strokeWidth={2}
          dot={<CustomDot />}
          activeDot={{ r: 6 }}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
