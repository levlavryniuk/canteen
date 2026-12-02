import { afterEach, beforeEach, expect, test } from "bun:test";
import { createServer } from "./server";

let server: ReturnType<typeof createServer>;
let base: string;

beforeEach(() => {
  server = createServer(0, "secret", "Test Canteen");
  base = `http://localhost:${server.port}`;
});

afterEach(() => {
  server.stop(true);
});

const order = (item: string, token = "secret") =>
  fetch(`${base}/orders`, {
    method: "POST",
    headers: { authorization: `Bearer ${token}` },
    body: JSON.stringify({ item }),
  });

test("health reports ok", async () => {
  const res = await fetch(`${base}/health`);
  expect(res.status).toBe(200);
  expect((await res.json()).status).toBe("ok");
});

test("menu uses the configured canteen name", async () => {
  const res = await fetch(`${base}/menu`);
  expect((await res.json()).canteen).toBe("Test Canteen");
});

test("an order is stored and listed", async () => {
  const created = await order("soup");
  expect(created.status).toBe(201);
  expect((await created.json()).id).toBe(1);
  const list = await (await fetch(`${base}/orders`)).json();
  expect(list.orders[0].item).toBe("soup");
});

test("an order needs the token", async () => {
  expect((await order("soup", "wrong")).status).toBe(401);
});

test("an unknown item is rejected", async () => {
  expect((await order("pizza")).status).toBe(400);
});

test("tea can be ordered", async () => {
  const res = await order("tea");
  expect(res.status).toBe(201);
});
