import { createServer } from "./server";

const token = process.env.ORDER_TOKEN;
if (!token) {
  console.error("ORDER_TOKEN must be set");
  process.exit(1);
}

const server = createServer(
  Number(process.env.PORT ?? 8080),
  token,
  process.env.CANTEEN_NAME ?? "Canteen",
);
console.log(`listening on ${server.port}`);

process.on("SIGTERM", () => {
  console.log("shutting down");
  server.stop();
  process.exit(0);
});
