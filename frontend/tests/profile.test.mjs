import assert from "node:assert/strict";
import { test } from "node:test";
import { loadProfile, mergeProfile, profileSourceLabel, visiblePeer } from "../src/profile.ts";

test("loads the current profile through the shared GET API helper", async (context) => {
  let request;
  context.mock.method(globalThis, "fetch", async (url, options) => {
    request = { url, options };
    return Response.json({ operation_status: "complete" });
  });

  await loadProfile();

  assert.equal(request.url, "/api/profile/me");
  assert.equal(request.options.method, undefined);
  assert.equal(request.options.credentials, "include");
});

test("retains previously visible source data when a retry reports that source unavailable", () => {
  const previous = {
    operation_status: "complete",
    postgresql: { status: "available", data: { student: { nombre: "Ana" }, assignment: null, project: null } },
    mongodb: { status: "available", data: { reportes: [{ periodo: "2026-01" }] } },
    neo4j: { status: "available", data: { recommendations: [], peers: [] } },
  };
  const retry = {
    operation_status: "partial",
    postgresql: { status: "available", data: { student: { nombre: "Ana María" }, assignment: null, project: null } },
    mongodb: { status: "unavailable", data: null },
    neo4j: { status: "unknown", data: null },
  };

  const merged = mergeProfile(previous, retry);

  assert.equal(merged.operation_status, "partial");
  assert.equal(merged.postgresql.data.student.nombre, "Ana María");
  assert.equal(merged.mongodb.status, "unavailable");
  assert.deepEqual(merged.mongodb.data, previous.mongodb.data);
  assert.equal(merged.neo4j.status, "unknown");
  assert.deepEqual(merged.neo4j.data, previous.neo4j.data);
});

test("labels absent and unavailable sources distinctly and exposes no peer identifier or metadata", () => {
  assert.match(profileSourceLabel("absent_confirmed"), /sin datos/i);
  assert.match(profileSourceLabel("unavailable"), /no disponible/i);
  assert.deepEqual(visiblePeer({ id: "secret", nombre: "Lucía", competencias: ["Clínica"], href: "/private" }), {
    nombre: "Lucía",
    competencias: ["Clínica"],
  });
});

test("does not treat an unavailable source placeholder as a confirmed empty result", () => {
  const profile = mergeProfile(null, {
    operation_status: "partial",
    postgresql: { status: "available", data: { student: { nombre: "Lucía" } } },
    mongodb: { status: "available", data: { reportes: [] } },
    neo4j: { status: "unavailable", data: { recommendations: [], peers: [] } },
  });
  assert.equal(profile.neo4j.status, "unavailable");
  assert.equal(profile.neo4j.data, null);
  assert.equal(profile.postgresql.data.student.nombre, "Lucía");
});
