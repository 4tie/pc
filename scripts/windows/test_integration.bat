@echo off
REM Run Windows integration tests.
REM Must be run on Windows with administrator privileges where required.
REM Set ENABLE_INTEGRATION_TESTS=true to enable.

set ENABLE_INTEGRATION_TESTS=true
pytest tests/integration -m "integration and windows_only" -v --tb=short
