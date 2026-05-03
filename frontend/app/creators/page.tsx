"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

type Creator = {
  id: number;
  full_name: string;
  telegram_username: string | null;
  status: string;
};

export default function CreatorsPage() {
  const [rows, setRows] = useState<Creator[]>([]);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    apiFetch("/api/v1/creators")
      .then((r) => setRows(r as Creator[]))
      .catch((e: Error) => setErr(e.message));
  }, []);

  return (
    <div>
      <nav className="nav">
        <Link href="/dashboard">Dashboard</Link>
        <Link href="/creators">Креаторы</Link>
        <Link href="/videos">Ролики</Link>
      </nav>
      <h2>Креаторы</h2>
      {err && <p style={{ color: "#f87171" }}>{err}</p>}
      <div className="card">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Имя</th>
              <th>Telegram</th>
              <th>Статус</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((c) => (
              <tr key={c.id}>
                <td>{c.id}</td>
                <td>{c.full_name}</td>
                <td>{c.telegram_username}</td>
                <td>{c.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
