import assert from "node:assert/strict";
import { test } from "node:test";
import { api, ApiError, projectionNotice } from "../src/api.ts";

test("labels a pending projection without claiming the whole operation is complete", () => {
  assert.match(projectionNotice({ operation_status: "partial", projection_status: "pending" }), /pendiente/i);
  assert.equal(projectionNotice({ operation_status: "committed", projection_status: "not_required" }), "");
});

test("preserves the HTTP status and the structured API detail", async (context) => {
  context.mock.method(globalThis, "fetch", async () => new Response(
    JSON.stringify({ detail: "graph unavailable" }),
    { status: 503 },
  ));

  await assert.rejects(api("/graph/recommendations/example"), (error) => {
    assert.ok(error instanceof ApiError);
    assert.equal(error.status, 503);
    assert.equal(error.message, "graph unavailable");
    return true;
  });
});

test("extracts a user-facing message from a typed conflict detail", async (context) => {
  context.mock.method(globalThis, "fetch", async () => new Response(
    JSON.stringify({ detail: { code: "rr003", message: "El proyecto está cerrado." } }),
    { status: 409 },
  ));
  await assert.rejects(api("/assignments"), /El proyecto está cerrado/);
});
