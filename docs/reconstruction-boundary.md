# Reconstruction Boundary

## What This Public Repo Keeps

- unique worker identity
- shared-state coordination through files
- manager heartbeat and applicant lists
- simple failover logic
- queued job assignment and worker lifecycle
- a small update-client concept

## What It Intentionally Drops

- raw FTP credentials and mounted remote paths
- pickled runtime state from the original environment
- hardcoded Raspberry Pi and desktop-specific assumptions
- UI-driven launching through `pcmanfm`, Alt+F2, or VS Code hotkeys
- live business payload jobs containing credentials or private recipients

## Why The Runtime Changes

The historical system depended on whatever tools were available:

- FTP-mounted directories
- per-agent pickle files
- UI automation to open and run scripts remotely

That was inventive, but publishing it raw would expose secrets and make the concept harder to understand. The public version keeps the architecture while replacing the execution details with:

- local JSON state
- Python-based job dispatch
- safe illustrative payload jobs

## Honest Limits

This repo is not a full export of the historical HSN runtime. It is a shaped reconstruction meant to show:

- how workers joined the network
- how the manager stayed alive
- how jobs were assigned
- how the system recovered when the manager disappeared

That is the strongest safe public slice of the package.
