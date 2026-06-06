# Lineage

## Historical Source Family

This reconstruction is based primarily on:

- `E:\7k data\HSN`

Supporting lineage context came from:

- `E:\7k data\Ras4Backup\HSN`
- `E:\7k data\HSD\HSUpdate`
- `E:\7k data\HSD\HSJobs`

## Public Mapping

### Worker Identity And Startup Pattern

Historical sources:

- `HSnaming.py`
- `HSstart.py`

Public targets:

- `src/network/registry.py`
- `src/network/worker.py`

Public emphasis:

- stable worker identity
- worker registration
- startup that ensures a node can join the network safely

### Shared-State Control Plane Pattern

Historical sources:

- `HSAgentOps.py`
- `HSAgentIDs/`
- shared pickle files in the HSN runtime

Public target:

- `src/network/shared_state.py`

Public emphasis:

- local file-backed coordination
- clear JSON state instead of opaque runtime residue

### Manager Pattern

Historical source:

- `HSmstq.py`

Public target:

- `src/network/manager.py`

Public emphasis:

- heartbeat updates
- applicant-based leadership takeover
- queued-to-active job movement

### Worker Execution Pattern

Historical source:

- `HSAgentOps.py`

Public target:

- `src/network/worker.py`
- `src/runtime/launcher.py`

Public emphasis:

- worker availability reporting
- assigned job execution
- return to idle after job completion

### Update Concept

Historical source:

- `HSupdate.py`

Public target:

- `src/update/update_client.py`

Public emphasis:

- a minimal fleet update story
- version intent, not raw remote replacement logic
