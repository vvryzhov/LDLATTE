"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

export default function DashboardPage() {
  const [summary, setSummary] = useState<Record<string, unknown> | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    apiFetch("/api/v1/analytics/summary")
      .then(setSummary)
      .catch((e: Error) => setErr(e.message));
  }, []);

  return (
    <div>
      <nav className="nav">
        <Link href="/dashboard">Dashboard</Link>
        <Link href="/creators">Креаторы</Link>
        <Link href="/videos">Ролики</Link>
        <Link href="/moderation">Модерация</Link>
        <Link href="/products">Артикулы</Link>
        <Link href="/analytics">Аналитика</Link>
        <Link href="/settings">Настройки</Link>
      </nav>
      <h2>Сводка</h2>
      {err && <p style={{ color: "#f87171" }}>{err}</p>}
      {summary && (
        <div className="card">
          <pre style={{ whiteSpace: "pre-wrap" }}>{JSON.stringify(summary, null, 2)}</pre>
        </div>
      )}
    </div>
  );
}
