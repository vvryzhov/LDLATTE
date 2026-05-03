"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

type Video = {
  id: number;
  url: string;
  status: string;
  manual_views: number;
  creator_name?: string;
  platform_code?: string;
  wb_article?: string;
};

export default function VideosPage() {
  const [rows, setRows] = useState<Video[]>([]);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    apiFetch("/api/v1/videos?limit=50")
      .then((r) => setRows(r as Video[]))
      .catch((e: Error) => setErr(e.message));
  }, []);

  return (
    <div>
      <nav className="nav">
        <Link href="/dashboard">Dashboard</Link>
        <Link href="/videos">Ролики</Link>
      </nav>
      <h2>Ролики</h2>
      {err && <p style={{ color: "#f87171" }}>{err}</p>}
      <div className="card">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Креатор</th>
              <th>Площадка</th>
              <th>Артикул</th>
              <th>Статус</th>
              <th>Просмотры</th>
              <th>Ссылка</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((v) => (
              <tr key={v.id}>
                <td>{v.id}</td>
                <td>{v.creator_name}</td>
                <td>{v.platform_code}</td>
                <td>{v.wb_article}</td>
                <td>{v.status}</td>
                <td>{v.manual_views}</td>
                <td style={{ wordBreak: "break-all" }}>{v.url}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
