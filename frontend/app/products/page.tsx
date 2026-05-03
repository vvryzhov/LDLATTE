"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

type Product = {
  id: number;
  wb_article: string;
  title: string;
  creator_id: number;
  is_active: boolean;
};

export default function ProductsPage() {
  const [rows, setRows] = useState<Product[]>([]);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    apiFetch("/api/v1/products")
      .then((r) => setRows(r as Product[]))
      .catch((e: Error) => setErr(e.message));
  }, []);

  return (
    <div>
      <nav className="nav">
        <Link href="/dashboard">Dashboard</Link>
        <Link href="/products">Артикулы</Link>
      </nav>
      <h2>Артикулы / товары</h2>
      {err && <p style={{ color: "#f87171" }}>{err}</p>}
      <div className="card">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Артикул</th>
              <th>Название</th>
              <th>Креатор ID</th>
              <th>Активен</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((p) => (
              <tr key={p.id}>
                <td>{p.id}</td>
                <td>{p.wb_article}</td>
                <td>{p.title}</td>
                <td>{p.creator_id}</td>
                <td>{p.is_active ? "да" : "нет"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
