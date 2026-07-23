# ADR-003 — Use structlog for application logging

**Date:** Phase 0  
**Status:** Accepted

## Decision

Use `structlog` for all application logging rather than the Python stdlib
`logging` module directly.

## Rationale

- Structured (key=value) log records are easier to parse, search, and feed
  into log-aggregation tools.
- The processor chain makes it straightforward to add the redaction processor
  as a single, tested step rather than filtering in each log call.
- `structlog.make_filtering_bound_logger` provides efficient level filtering
  without runtime overhead on suppressed messages.
- The dual-output pattern (JSON to file, human-readable to console in dev)
  is cleanly supported by swapping the renderer.

## Consequences

- All logging calls use `structlog.get_logger(__name__)` rather than
  `logging.getLogger(__name__)`.
- The stdlib root logger is still configured (structlog routes through it)
  so that third-party libraries using stdlib logging are also captured.
- Tests that check log output use structlog's testing utilities or capture
  the stdlib handler output.
