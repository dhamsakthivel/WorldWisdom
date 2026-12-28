"use client";

import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function AdminPage() {
  const [token, setToken] = useState("");
  const [overview, setOverview] = useState<Record<string, number> | null>(null);
  const [passages, setPassages] = useState<{ id: string; stable_ref: string; original_text: string; publication_status: string }[]>([]);
  const [audit, setAudit] = useState<{ action: string; entity_id: string; created_at: string | null }[]>([]);
  const [message, setMessage] = useState("");

  async function authed(path: string, init?: RequestInit) {
    const response = await fetch(`${API}${path}`, {
      ...init,
      headers: { "X-Admin-Token": token, ...(init?.headers || {}) },
    });
    if (!response.ok) throw new Error(await response.text());
    return response.json();
  }

  async function refresh() {
    const data = await authed("/admin/overview");
    setOverview(data);
    const list = await authed("/admin/passages?limit=12");
    setPassages(list.items);
    const logs = await authed("/admin/audit");
    setAudit(logs.items);
  }

  useEffect(() => {
    const saved = localStorage.getItem("ww.admin.token");
    if (saved) setToken(saved);
  }, []);

  return (
    <main className="mx-auto max-w-5xl px-6 py-10">
      <p className="text-sm tracking-[0.18em] text-[var(--gold)] uppercase">World Wisdom</p>
      <h1 className="mt-2 text-4xl">Content administration</h1>
      <p className="mt-3 max-w-2xl text-sm">
        Register sources, ingest approved editions, review original passages, publish, and roll back. Publication decisions are written to the audit log.
      </p>
      <form
        className="mt-6 flex flex-col gap-2 sm:flex-row"
        onSubmit={(event) => {
          event.preventDefault();
          localStorage.setItem("ww.admin.token", token);
          refresh().catch((error) => setMessage(String(error)));
        }}
      >
        <input
          value={token}
          onChange={(event) => setToken(event.target.value)}
          placeholder="Admin token"
          className="flex-1 rounded-full border px-4 py-2"
          type="password"
        />
        <button className="rounded-full bg-[var(--forest)] px-5 py-2 text-[var(--ivory)]">Open</button>
      </form>
      {message && <p className="mt-4 text-sm">{message}</p>}
      {overview && (
        <section className="mt-8 grid gap-4 md:grid-cols-4">
          {Object.entries(overview).map(([key, value]) => (
            <div key={key} className="rounded-2xl border p-4">
              <p className="text-xs uppercase tracking-wide">{key.replaceAll("_", " ")}</p>
              <p className="mt-2 text-3xl">{value}</p>
            </div>
          ))}
        </section>
      )}
      <div className="mt-8 flex flex-wrap gap-3">
        <button
          className="rounded-full bg-[var(--forest)] px-4 py-2 text-[var(--ivory)]"
          onClick={() =>
            authed("/admin/ingest/thirukkural?publish=true", { method: "POST" })
              .then(() => refresh())
              .then(() => setMessage("Thirukkural ingested and published."))
              .catch((error) => setMessage(String(error)))
          }
        >
          Ingest and publish Thirukkural
        </button>
        <button
          className="rounded-full border px-4 py-2"
          onClick={() =>
            authed("/admin/rollback/thirukkural", { method: "POST" })
              .then(() => refresh())
              .then(() => setMessage("Thirukkural rolled back to review."))
              .catch((error) => setMessage(String(error)))
          }
        >
          Roll back publication
        </button>
        <button
          className="rounded-full border px-4 py-2"
          onClick={() =>
            authed("/admin/publish/thirukkural", { method: "POST" })
              .then(() => refresh())
              .then(() => setMessage("Thirukkural published."))
              .catch((error) => setMessage(String(error)))
          }
        >
          Publish reviewed content
        </button>
      </div>
      <section className="mt-10">
        <h2 className="text-2xl">Original passages</h2>
        {passages.length === 0 && <p className="mt-3 text-sm">Enter the admin token to review original passages.</p>}
        <ul className="mt-4 space-y-3">
          {passages.map((passage) => (
            <li key={passage.id} className="rounded-2xl border p-4">
              <p className="text-xs">{passage.stable_ref} · {passage.publication_status}</p>
              <p className="mt-2 whitespace-pre-wrap">{passage.original_text}</p>
            </li>
          ))}
        </ul>
      </section>
      <section className="mt-10">
        <h2 className="text-2xl">Audit log</h2>
        {audit.length === 0 && <p className="mt-3 text-sm">Publication decisions appear here after an authorized action.</p>}
        <ul className="mt-4 space-y-2 text-sm">
          {audit.map((row, index) => (
            <li key={index}>
              {row.created_at} · {row.action} · {row.entity_id}
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}
