# External Rust hero_router and hero_proc Integration

Blood Navigator does **not** embed `hero_router` or `hero_proc`. It treats both as external Rust system services running on the host machine.

## Socket Discovery

The `router_client` package discovers the local Hero OS sockets following `/skill:hero_sockets` and `/skill:hero_router`:

1. Read `PATH_SOCKETS` from environment (`std.sys.Env.var("PATH_SOCKETS")`), defaulting to `$HOME/hero/var/sockets`.
2. Check for the local router sockets:
   - `$PATH_SOCKETS/local/hero_router/rpc.sock` (HTTP JSON-RPC gateway)
   - `$PATH_SOCKETS/local/hero_router/rpc_bin.sock` (Binary RPC via `lib/rpcbin`)
3. Check for the local process manager socket:
   - `$PATH_SOCKETS/local/hero_proc/rpc.sock` / `rpc_bin.sock`

## Capabilities and Operations

`router_client` exposes a clean, non-blocking data model (`RouterSnapshot`) for the Navigator UI:

- **`probe()`**: Detects whether `hero_router` and `hero_proc` sockets exist and are reachable on the system.
- **Service & Domain Catalog**: Lists discovered services, domains, socket status, and node identity (`local` or remote peers).
- **Process / Job Status**: Lists running services and recent jobs from external `hero_proc` when reachable.
- **RPC Invocation**: Formats and dispatches JSON-RPC / `rpcbin` calls to `/<node>/<service>/api/<domain>/rpc` for `hflow_ui` `rpc` actions and the System Explorer.

## Graceful Standalone Mode

When `blood_navigator` runs in a clean environment or test container where `hero_router` or `hero_proc` is not started:

- The app **never crashes or blocks** on startup.
- The status chip clearly reports `Standalone (No Router)` with a `Retry Connection` action.
- Built-in `.hflow` apps, the UI Studio, Books, Browser, and Settings remain 100% functional.
- Once `hero_router` / `hero_proc` starts on the system, clicking `Refresh` in the System Explorer connects live.
