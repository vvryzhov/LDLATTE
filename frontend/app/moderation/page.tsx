"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

type Video = {
  id: number;
  url: string;
  creator_name?: string;
  platform_code?: string;
  wb_article?: string;
  manual_views: number;
};

export default function ModerationPage() {
  const [rows, setRows] = useState<Video[]>([]);
  const [err, setErr] = useState<string | null>(null);

  async function load() {
    try {
      const r = (await apiFetch("/api/v1/videos?status=pending_moderation&limit=100")) as Video[];
      setRows(r);
    } catch (e) {
      setErr((e as Error).message);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function approve(id: number) {
    await apiFetch(`/api/v1/videos/${id}/approve`, { method: "POST" });
    await load();
  }

  async function reject(id: number) {
    const reason = window.prompt("Причина отклонения") || "Без указания причины";
    await apiFetch(`/api/v1/videos/${id}/reject`, {
      method: "POST",
      body: JSON.stringify({ reason }),
    });
    await load();
  }

  return (
    <div>
      <nav className="nav">
        <Link href="/dashboard">Dashboard</Link>
        <Link href="/moderation">Модерация</Link>
      </nav>
      <h2>Модерация роликов</h2>
      {err && <p style={{ color: "#f87171" }}>{err}</p>}
      <div className="card">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Креатор</th>
              <th>Ссылка</th>
              <th>Площадка</th>
              <th>Артикул</th>
              <th>Просмотры</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {rows.map((v) => (
              <tr key={v.id}>
                <td>{v.id}</td>
                <td>{v.creator_name}</td>
                <td style={{ wordBreak: "break-all" }}>{v.url}</td>
                <td>{v.platform_code}</td>
                <td>{v.wb_article}</td>
                <td>{v.manual_views}</td>
                <td>
                  <button type="button" onClick={() => approve(v.id)} style={{ marginRight: 8 }}>
                    Одобрить
                  </button>
                  <button type="button" onClick={() => reject(v.id)}>
                    Отклонить
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
