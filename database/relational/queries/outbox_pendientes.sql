-- Eventos pendientes para el despachador de proyecciones derivadas.
SELECT id, event_type, aggregate_type, aggregate_id, attempts, available_at
FROM outbox_events
WHERE status = 'pending'
  AND available_at <= now()
ORDER BY created_at
LIMIT 50;
