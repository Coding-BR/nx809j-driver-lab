-- Observed route for the 2026-11-29 NX809J stock trace. Recheck the IRQ and SPI
-- address through sysfs before analyzing a capture from another boot or board.
WITH target AS (
  SELECT 454 AS irq, 'synaptics_tcm' AS irq_name, 19 AS bus, 0 AS chip, 20000000 AS window_ns
),
irq_entries AS (
  SELECT f.ts
  FROM ftrace_event f, target t
  WHERE f.name = 'irq_handler_entry'
    AND extract_arg(f.arg_set_id, 'irq') = t.irq
    AND extract_arg(f.arg_set_id, 'name') = t.irq_name
),
irq_exits AS (
  SELECT f.ts
  FROM ftrace_event f, target t
  WHERE f.name = 'irq_handler_exit'
    AND extract_arg(f.arg_set_id, 'irq') = t.irq
),
spi_events AS (
  SELECT f.name, f.ts
  FROM ftrace_event f, target t
  WHERE f.name IN (
    'spi_message_submit', 'spi_message_start', 'spi_message_done',
    'spi_transfer_start', 'spi_transfer_stop'
  )
    AND extract_arg(f.arg_set_id, 'bus_num') = t.bus
    AND extract_arg(f.arg_set_id, 'chip_select') = t.chip
),
paired AS (
  SELECT (
    SELECT min(s.ts) - i.ts
    FROM spi_events s
    WHERE s.name = 'spi_message_submit'
      AND s.ts BETWEEN i.ts AND i.ts + t.window_ns
  ) AS delay_ns
  FROM irq_entries i, target t
)
SELECT
  (SELECT end_ts - start_ts FROM trace_bounds) AS trace_duration_ns,
  (SELECT count(*) FROM irq_entries) AS irq_entries,
  (SELECT count(*) FROM irq_exits) AS irq_exits,
  (SELECT count(*) FROM spi_events WHERE name = 'spi_message_submit') AS spi_messages_submitted,
  (SELECT count(*) FROM spi_events WHERE name = 'spi_message_done') AS spi_messages_completed,
  (SELECT count(*) FROM spi_events WHERE name = 'spi_transfer_start') AS spi_transfers_started,
  (SELECT count(*) FROM spi_events WHERE name = 'spi_transfer_stop') AS spi_transfers_completed,
  (SELECT count(delay_ns) FROM paired) AS irq_entries_with_following_spi_submission,
  (SELECT min(delay_ns) FROM paired) AS irq_to_spi_min_ns,
  (SELECT max(delay_ns) FROM paired) AS irq_to_spi_max_ns,
  (SELECT count(*) FROM stats
   WHERE value <> 0 AND (
     severity <> 'info' OR name LIKE '%loss%' OR name LIKE '%overrun%' OR name LIKE '%overwrite%'
   )) AS nonzero_error_or_loss_counters;
