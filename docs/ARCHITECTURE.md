# Architecture — Windows Control Center

## Layer Diagram

```
┌─────────────────────────────────────────────────────────┐
│  UI Layer (PySide6 QWidgets)                            │
│  • Displays state received via Qt signals               │
│  • Sends user intent via ViewModel methods              │
│  • Never calls system APIs directly                     │
└───────────────────────┬─────────────────────────────────┘
                        │ signals / method calls
┌───────────────────────▼─────────────────────────────────┐
│  ViewModel Layer                                        │
│  • Owns page state                                      │
│  • Validates user input                                 │
│  • Dispatches async tasks via TaskRunner                │
│  • Never contains raw command strings                   │
└───────────────────────┬─────────────────────────────────┘
                        │ typed service calls
┌───────────────────────▼─────────────────────────────────┐
│  Application / Service Layer                            │
│  • Implements use cases (query, start, stop, scan, …)  │
│  • Delegates to infrastructure through typed interfaces │
│  • Enforces operation framework for state changes       │
└───────────────────────┬─────────────────────────────────┘
                        │ typed adapter calls
┌───────────────────────▼─────────────────────────────────┐
│  Infrastructure Layer                                   │
│  • Windows APIs, PowerShell, registry, WMI, Winget      │
│  • Process management (psutil + Win32)                  │
│  • File system, network, persistence                    │
└───────────────────────┬─────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────┐
│  Domain Layer                                           │
│  • Models, enums, value objects                         │
│  • Pure Python — no PySide6, no infrastructure imports  │
└─────────────────────────────────────────────────────────┘
```

## Module System

Each feature module (`modules/<name>/`) is self-contained and provides:
- `ModuleDescriptor` registered in `ModuleRegistry`
- View factory (Phase 1+)
- ViewModel factory (Phase 1+)
- Service registrations in the DI container

The application never uses `if module == "services": ...` dispatch.
Navigation and loading are driven entirely by the module registry.

## Dependency Injection

`DependencyContainer` is built during bootstrap and passed to the module
system. Services are registered against their interface type. ViewModels
resolve services from the container rather than instantiating them directly.

## Operation Framework

Every state-changing action (`RiskLevel` > `READ_ONLY`) must:
1. Produce an `OperationRequest`
2. Pass capability and permission checks
3. Show a preview and confirmation dialog (where risk requires it)
4. Execute through an `OperationFramework` subclass
5. Return an `OperationResult` — never a raw bool or exit code
6. Write an audit record

## Threading

Long-running operations must use `TaskRunner` (QThreadPool-based).
Qt widgets must never be updated directly from worker threads.
Progress is reported via Qt signals.
