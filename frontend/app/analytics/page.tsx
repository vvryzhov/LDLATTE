"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

export default function AnalyticsPage() {
  const [rows, setRows] = useState<unknown[]>([]);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    apiFetch("/api/v1/analytics/creators")
      .then((r) => setRows(r as unknown[]))
      .catch((e: Error) => setErr(e.message));
  }, []);

  return (
    <div>
      <nav className="nav">
        <Link href="/dashboard">Dashboard</Link>
        <Link href="/analytics">Аналитика</Link>
      </nav>
      <h2>Аналитика</h2>
      {err && <p style={{ color: "#f87171" }}>{err}</p>}
      <div className="card">
        <pre style={{ whiteSpace: "pre-wrap" }}>{JSON.stringify(rows, null, 2)}</pre>
      </div>
    </div>
  );
}
