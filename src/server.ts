import { hostname } from "node:os";

export const MENU = ["soup", "sandwich", "salad", "coffee", "tea"];

type Order = { id: number; item: string; pod: string };

export function createServer(port: number, token: string, canteen: string) {
  const orders: Order[] = [];
  const pod = hostname();

  return Bun.serve({
    port,
    async fetch(req) {
      const { pathname } = new URL(req.url);

      if (req.method === "GET" && pathname === "/health") {
        return Response.json({ status: "ok", pod });
      }
      if (req.method === "GET" && pathname === "/menu") {
        return Response.json({ canteen, menu: MENU, pod });
      }
      if (req.method === "GET" && pathname === "/orders") {
        return Response.json({ orders, pod });
      }
      if (req.method === "POST" && pathname === "/orders") {
        if (req.headers.get("authorization") !== `Bearer ${token}`) {
          return Response.json({ error: "bad or missing token" }, { status: 401 });
        }
        const body = await req.json().catch(() => null);
        const item = body?.item;
        if (typeof item !== "string" || !MENU.includes(item)) {
          return Response.json({ error: `item must be one of ${MENU.join(", ")}` }, { status: 400 });
        }
        const order = { id: orders.length + 1, item, pod };
        orders.push(order);
        return Response.json(order, { status: 201 });
      }
      return Response.json({ error: "not found" }, { status: 404 });
    },
  });
}
