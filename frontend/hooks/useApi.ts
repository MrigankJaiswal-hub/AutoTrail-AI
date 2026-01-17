// hooks/useApi.ts
const RAW_BASE = process.env.NEXT_PUBLIC_API_BASE || "";

// Normalize once at module load
const BASE = (() => {
  if (!RAW_BASE) throw new Error("NEXT_PUBLIC_API_BASE not set");
  return RAW_BASE.replace(/\/+$/, "");
})();

function buildUrl(path: string) {
  const p = path.startsWith("/") ? path : `/${path}`;
  return `${BASE}${p}`;
}

type TimeoutSignal =
  | { signal: AbortSignal; cancel: () => void }
  | undefined;

function makeTimeoutSignal(timeoutMs?: number, upstream?: AbortSignal | null): TimeoutSignal {
  if (!timeoutMs && !upstream) return undefined;
  const controller = new AbortController();
  let timer: ReturnType<typeof setTimeout> | undefined;

  const abortAll = (reason?: any) => {
    try { controller.abort(reason); } catch {}
    if (timer) clearTimeout(timer);
  };

  if (timeoutMs) {
    timer = setTimeout(
      () => abortAll(
        typeof DOMException !== "undefined"
          ? new DOMException("Timeout", "AbortError")
          : undefined
      ),
      timeoutMs
    );
  }
  if (upstream) {
    if (upstream.aborted) abortAll((upstream as any).reason);
    upstream.addEventListener("abort", () => abortAll((upstream as any).reason), { once: true });
  }
  return { signal: controller.signal, cancel: () => { if (timer) clearTimeout(timer); } };
}

async function parseError(resp: Response) {
  let body = "";
  try { body = await resp.text(); } catch {}
  const note = body ? ` ${body}` : "";
  throw new Error(`${resp.status} ${resp.statusText}${note}`);
}

export async function apiGet(path: string, opts: RequestInit = {}, timeoutMs = 60000) {
  const merged = makeTimeoutSignal(timeoutMs || undefined, opts.signal ?? undefined);
  try {
    const r = await fetch(buildUrl(path), { cache: "no-store", ...opts, signal: merged?.signal });
    if (!r.ok) await parseError(r);
    return r.json().catch(() => undefined);
  } catch (e: any) {
    if (e?.name === "AbortError") return undefined; // no-op on abort
    throw e;
  } finally {
    merged?.cancel?.();
  }
}

export async function apiPost(path: string, body: unknown, opts: RequestInit = {}, timeoutMs = 120000) {
  // ↑ give posts a generous timeout (2m) so your agent stub never “aborts” during dev
  const merged = makeTimeoutSignal(timeoutMs || undefined, opts.signal ?? undefined);
  try {
    const r = await fetch(buildUrl(path), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      ...opts,
      signal: merged?.signal,
    });
    if (!r.ok) await parseError(r);
    // Be tolerant of empty body (shouldn’t happen, but avoids cryptic errors)
    return r.json().catch(() => ({} as any));
  } catch (e: any) {
    if (e?.name === "AbortError") return undefined; // treat aborted as undefined
    throw e;
  } finally {
    merged?.cancel?.();
  }
}
