# Architecture

## Purpose

This repo demonstrates the clearest public-safe slice of the historical HSN system:

- worker registration with stable identity
- a shared-state control plane
- manager heartbeat and failover
- job assignment to available workers
- worker return to idle after job completion

## Data Flow

1. A worker gets or creates an identity through `registry.py`.
2. The worker writes an availability record into shared state.
3. Nodes inspect manager heartbeat freshness.
4. If the manager is missing, nodes add themselves to an applicant list.
5. The first applicant becomes manager and writes new heartbeats.
6. The manager assigns queued jobs to available workers.
7. Workers claim the assigned job, run it, record completion, and return to idle.

## Main Parts

### Shared State

`src/network/shared_state.py`

- provides a local file-backed control plane
- stores worker records, queued jobs, active jobs, completed jobs, and manager files
- stands in for the historical FTP-backed coordination layer

### Registry

`src/network/registry.py`

- creates stable worker identities
- registers nodes into shared state
- mirrors the role of `HSnaming.py` and `HSstart.py`

### Manager

`src/network/manager.py`

- updates manager heartbeat
- runs applicant-based leader election
- assigns queued jobs to available workers
- mirrors the core scheduler role from `HSmstq.py`

### Worker

`src/network/worker.py`

- refreshes worker heartbeat and availability
- detects stale manager state
- applies for leadership when needed
- runs assigned jobs and returns to idle
- mirrors the worker loop in `HSAgentOps.py`

### Runtime Launcher

`src/runtime/launcher.py`

- resolves safe sample jobs by name
- replaces the historical desktop/editor launch flow with direct Python callables

### Jobs And Update

`src/jobs/`

- contains safe illustrative payload jobs

`src/update/update_client.py`

- provides a minimal fleet update concept

## What Is Intentionally Missing

- raw FTP login logic
- mounted remote paths
- UI automation through keyboard control
- live account credentials inside job payloads
- private runtime pickles and saved environment residue
