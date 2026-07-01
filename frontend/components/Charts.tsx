'use client';

import { useLocale } from 'next-intl';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { fmtCompact, fmtMonth } from '@/lib/format';

const COLORS = ['#6366f1', '#0ea5e9', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6', '#14b8a6'];

type Point = { label: string; value: number | null };

export function TrendChart({ data }: { data: { period: string; value: number | null }[] }) {
  const locale = useLocale();
  const d = data.map((p) => ({ name: fmtMonth(p.period, locale), value: p.value ?? 0 }));
  return (
    <ResponsiveContainer width="100%" height={260}>
      <AreaChart data={d} margin={{ top: 10, right: 12, left: 0, bottom: 0 }}>
        <defs>
          <linearGradient id="trendFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#6366f1" stopOpacity={0.35} />
            <stop offset="100%" stopColor="#6366f1" stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
        <XAxis dataKey="name" tickLine={false} axisLine={false} />
        <YAxis tickFormatter={(v) => fmtCompact(Number(v), locale)} tickLine={false} axisLine={false} width={46} />
        <Tooltip formatter={(v) => fmtCompact(Number(v), locale)} />
        <Area type="monotone" dataKey="value" stroke="#6366f1" strokeWidth={2} fill="url(#trendFill)" />
      </AreaChart>
    </ResponsiveContainer>
  );
}

export function BreakdownBar({ data }: { data: Point[] }) {
  const locale = useLocale();
  const d = data.map((x) => ({ name: x.label, value: x.value ?? 0 }));
  return (
    <ResponsiveContainer width="100%" height={260}>
      <BarChart data={d} margin={{ top: 10, right: 12, left: 0, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
        <XAxis dataKey="name" tickLine={false} axisLine={false} interval={0} angle={-15} textAnchor="end" height={54} />
        <YAxis tickFormatter={(v) => fmtCompact(Number(v), locale)} tickLine={false} axisLine={false} width={46} />
        <Tooltip formatter={(v) => fmtCompact(Number(v), locale)} cursor={{ fill: 'rgba(99,102,241,0.08)' }} />
        <Bar dataKey="value" radius={[6, 6, 0, 0]}>
          {d.map((_, i) => (
            <Cell key={i} fill={COLORS[i % COLORS.length]} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}

export function ShareDonut({ data }: { data: Point[] }) {
  const locale = useLocale();
  const d = data.map((x) => ({ name: x.label, value: Math.max(x.value ?? 0, 0) }));
  return (
    <ResponsiveContainer width="100%" height={260}>
      <PieChart>
        <Pie data={d} dataKey="value" nameKey="name" innerRadius={54} outerRadius={90} paddingAngle={2}>
          {d.map((_, i) => (
            <Cell key={i} fill={COLORS[i % COLORS.length]} />
          ))}
        </Pie>
        <Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />
        <Tooltip formatter={(v) => fmtCompact(Number(v), locale)} />
      </PieChart>
    </ResponsiveContainer>
  );
}
