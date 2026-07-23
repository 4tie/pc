# Testing Strategy — Windows Control Center

## Test Categories

### Unit Tests (`tests/unit/`, marker: `unit`)
- Pure Python, no system dependencies
- Run on all platforms (Linux, Windows, macOS)
- Fast (< 1 second per test)
- Mock all infrastructure adapters
- Never modify the developer's registry, services, or system files

### UI Tests (`tests/ui/`, marker: `ui`)
- Require a display (real or offscreen)
- Use `pytest-qt` fixtures
- Test widget behaviour, navigation, state display
- Use mock services — no real Windows API calls

### Integration Tests (`tests/integration/`, marker: `integration`)
- Require `ENABLE_INTEGRATION_TESTS=true` environment variable
- Run on Windows CI runners
- Require isolated test targets (dedicated test service, test registry key, etc.)
- Must clean up all created resources

### Windows-Only Tests (marker: `windows_only`)
- Tests that only make sense on Windows
- Skipped automatically on other platforms

### Administrator Tests (marker: `requires_admin`)
- Require elevated privileges
- Run only in Windows CI with admin runner

## Mocking Policy

- Mocks are permitted only in automated tests.
- Production code paths must never receive mocked data.
- Infrastructure interfaces must be mockable (use abstract base classes or protocols).
- Never mock away the behaviour under test — mock only external dependencies.

## Test Safety Rules

Tests must never:
- Modify the developer's real Windows registry
- Start, stop, or change real Windows services
- Delete real files outside test temporary directories
- Make outbound network connections (except integration tests with explicit markers)
- Install or uninstall real software

## Quality Gates

All of the following must pass before any phase is marked complete:
- `ruff check src tests` — zero errors
- `mypy src` — zero errors in strict mode
- `pytest tests/unit -m unit` — all pass
- `pytest tests/ui` — all pass (where applicable)
- Previous phase tests still pass

## CI Configuration

- Ubuntu runner: lint, type check, unit tests
- Windows runner: unit tests + safe integration tests
