import { api } from "./api.ts";

export type SourceStatus = "available" | "absent_confirmed" | "unavailable" | "unknown";
export type ProfileSource<T = unknown> = { status: SourceStatus; data: T | null };

export type StudentProfile = {
  operation_status: "complete" | "partial";
  postgresql: ProfileSource<{ student?: Record<string, unknown> | null; assignment?: Record<string, unknown> | null; project?: Record<string, unknown> | null }>;
  mongodb: ProfileSource<Record<string, any> | null>;
  neo4j: ProfileSource<{ recommendations?: Array<Record<string, any>>; peers?: Array<Record<string, any>> } | null>;
};

const sourceLabels: Record<SourceStatus, string> = {
  available: "Disponible",
  absent_confirmed: "Sin datos confirmados",
  unavailable: "No disponible en este momento",
  unknown: "Estado sin confirmar",
};

export function profileSourceLabel(status: string | undefined): string {
  return sourceLabels[status as SourceStatus] ?? sourceLabels.unknown;
}

export function loadProfile(): Promise<StudentProfile> {
  return api("/profile/me");
}

export function visiblePeer(peer: Record<string, any>) {
  return {
    nombre: typeof peer.nombre === "string" ? peer.nombre : "",
    competencias: Array.isArray(peer.competencias)
      ? peer.competencias.filter((value: unknown): value is string => typeof value === "string")
      : [],
  };
}

function mergeSource<T>(previous: ProfileSource<T> | undefined, next: ProfileSource<T> | undefined): ProfileSource<T> {
  const status = next?.status ?? "unknown";
  const data = status === "available" || status === "absent_confirmed"
    ? next?.data ?? null
    : previous?.data ?? null;
  return { status: sourceLabels[status as SourceStatus] ? status as SourceStatus : "unknown", data };
}

export function mergeProfile(previous: StudentProfile | null, next: StudentProfile): StudentProfile {
  return {
    operation_status: next.operation_status,
    postgresql: mergeSource(previous?.postgresql, next.postgresql),
    mongodb: mergeSource(previous?.mongodb, next.mongodb),
    neo4j: mergeSource(previous?.neo4j, next.neo4j),
  };
}
