"use client";

import Link from "next/link";
import { useState } from "react";
import { apiFetch } from "@/lib/api";

export default function SettingsPage() {
  const [msg, setMsg] = useState<string | null>(null);

  async function exportSheets() {
    setMsg(null);
    try {
      await apiFetch("/api/v1/export/google-sheets", { method: "POST" });
      setMsg("Экспорт поставлен в очередь / выполнен (см. логи backend).");
    } catch (e) {
      setMsg((e as Error).message);
    }
  }

  async function syncWb() {
    setMsg(null);
    try {
      await apiFetch("/api/v1/integrations/wb/sync", { method: "POST" });
      setMsg("Синхронизация WB поставлена в очередь.");
    } catch (e) {
      setMsg((e as Error).message);
    }
  }

  return (
    <div>
      <nav className="nav">
        <Link href="/dashboard">Dashboard</Link>
        <Link href="/settings">Настройки</Link>
      </nav>
      <h2>Настройки / интеграции</h2>
      <div className="card">
        <p>WB API токен задаётся через API админом (POST /api/v1/integrations/wb/check).</p>
        <button type="button" onClick={syncWb} style={{ marginRight: 8 }}>
          Запустить WB sync
        </button>
        <button type="button" onClick={exportSheets}>
          Экспорт Google Sheets
        </button>
        {msg && <p>{msg}</p>}
      </div>
    </div>
  );
}
