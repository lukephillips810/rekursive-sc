# Rekursive orchestration core

Typed workflows and vocabulary-bound planning feed a shared Run record. These modules expose the validation and persistence mechanics around execution, with synthetic tests that require no model, simulator or hardware.

## Code map and significance

| Section | Classification | Engineering significance |
| --- | --- | --- |
| [Workflow graph](graph.py) | Graph validation | Typed ports, single-writer inputs, bounded literals, cycle detection and a separate adapter-availability gate. |
| [Planner semantics](planner.py) | Model-output validation | Vocabulary membership, argument bounds, scene-target resolution, status gates and canonical document hashes. |
| [Run journal](journal.py) | Local persistence | Process locks, append-only history, flushed writes, atomic snapshot replacement and recovery from incomplete history events. |
| [Schema subset](schema.py) | Contract validation | Dependency-free validation for the limited schema vocabulary used by Run records. |
| [Behavior tests](test_core.py) | Executable examples | Synthetic graphs and vocabularies plus actual temporary-file recovery and concurrent-process tests. |

## Run locally

Python 3.10 or newer on macOS/Linux (the journal uses POSIX `fcntl` locks):

```sh
cd engineering
python -m unittest discover -v
```

Only the Python standard library is required. Tests create temporary synthetic records and delete them afterward. No environment files, model weights, API calls or simulator installation are needed.

## How the boundaries work

A structurally valid graph can still be **Plan only**. Each option needs compatible ports and a supported robot; an option marked Real also needs a connected adapter. Explicit loop nodes break graph cycles for ordering but do not implement scheduling. Safety nodes validate configuration and remain Unconnected until an actual enforcement callback exists.

Planner semantics resolve steps against a supplied skill vocabulary and scene. Untested skills may be represented in a plan; the execution caller still decides whether they can run. Finite coordinates are not collision checks or workspace-bound checks. These functions expect structurally validated inputs and normalized registry records; they are not a complete parser for arbitrary hostile documents.

The journal treats history as authoritative and `run.json` as a replaceable snapshot. Callers hold the same process lock while reading, modifying and committing a record. Recovery skips malformed or mismatched events, preserves their bytes and rebuilds a stale snapshot from the latest valid event. Tests exercise four processes updating one record without losing increments.

## Tradeoffs and scope

Storage must be owned by a trusted local process. Symlink checks are a guard against accidental unsafe paths, not protection against a hostile process racing to replace the directory. The code flushes file contents and atomically replaces snapshots; it does not provide distributed transactions or a directory-fsync guarantee against every power-loss scenario. Callers enforce run identity before committing: recovery ignores events whose identity does not match the directory. Large histories would need compaction or indexed replay.

The schema helper supports the keywords used in the included tests; it is not a general JSON Schema implementation. Graph validation, planning validity, successful execution and physical safety remain separate decisions.

## Source and adaptations

The graph and planner logic come from Rekursive's workflow and planning runtime. Registry loading and robot XML access were removed in favor of explicit inputs. The journal extracts the existing lock, commit, replay and snapshot functions and accepts a caller-supplied schema. Application registries, run records, model integrations, control policies and hardware interfaces are excluded. The tests use new synthetic fixtures. The shorter [step-validation example](../examples/README.md) remains available. No additional redistribution license is granted by this package.
