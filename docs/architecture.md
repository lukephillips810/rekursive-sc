# Architecture and Run lifecycle

## Product surfaces share a runtime

Create converts a prompt into a plan; Worlds selects the environment; Workflows exposes the steps for refinement; My Duck and skill pages display history. These surfaces should refer to the same plan, world and Run identifiers rather than create disconnected demonstrations.

The local worker reuses the authoritative Run store and a SQLite queue adapter. Queue metadata tracks dispatch; the Run record carries the result. Rendering completes media for that result instead of creating a second claim of success.

```mermaid
stateDiagram-v2
  [*] --> Queued
  Queued --> Running
  Running --> Rendering
  Rendering --> Done
  Running --> Failed
  Rendering --> Failed
  Queued --> Failed
```

`Done` means simulation and media completed. Task success is a separate metric and stays unknown until a task evaluator provides evidence. A worker restart interrupts a job to Failed; retry creates a new Run rather than silently rewriting the failed attempt.

## Planner contract

The planner receives a prompt and a bounded skill vocabulary. The response identifies the exact vocabulary ID, revision and digest, the producing backend, ordered steps and validation outcome. It can return a plan, a request for a new skill, or a refusal. A grammar/template backend must be labeled as such; it cannot be represented as model inference.

Registration revalidates the plan. The inspected worker rejects sample plans, stale vocabularies, unknown skill arguments and unsupported target-aware execution. A registered plan ID cannot be reused with changed content. These checks prevent a visually plausible plan from becoming an arbitrary command channel.

## Publicly explainable interfaces

| Interface | Purpose | Boundary |
|---|---|---|
| Submit Run | Choose exactly one skill or registered plan, plus world and parameters | Accepted submission is queued work, not a successful behavior |
| Read Run | Lifecycle, progress, media, metrics and errors | Result evidence is authoritative across pages |
| List skill/duck Runs | Retrieve bounded history | A catalog entry without a Run is not measured |
| Media endpoint | Replay and poster for one Run | Video is associated evidence, not hardware proof |
| Planner registration | Bind accepted steps to a vocabulary | Missing skills cannot become executable placeholders |

## From a prompt to an inspectable behavior

The studio's useful unit is a versioned behavior with evidence. A prompt selects a robot and world, and the planner works against a bounded vocabulary. The registration boundary checks that vocabulary identity, revision and digest still match and that every step is executable by the supported runtime. A missing skill becomes an explicit training request or refusal instead of a placeholder action.

Accepted work receives a Run identifier before dispatch. The queue advances execution, the worker records physics state, and rendering attaches replay media to the same result. Product surfaces read that shared identity: a workflow editor, skill page and history view should agree on what ran, where it ran and what was measured. A retry is another attempt with another Run, preserving the failed attempt for diagnosis.

| Artifact | Required relationship | Why it matters |
|---|---|---|
| Plan | Exact skill vocabulary and backend identity | Prevent stale plans or template output masquerading as model reasoning |
| Registered plan | Immutable validated steps | Prevent changed content from reusing accepted identity |
| Run | Plan/skill, robot, world and parameters | Join execution context to the result |
| Replay | Media attached to that Run | Avoid unrelated video standing in for execution evidence |
| Metrics | Measured state and evaluator provenance | Separate completed processing from achieved behavior |

## Worlds, perception and action models

The broader product combines generated visual environments with a physics representation and closed-loop policy evaluation: render observations, query a policy, apply actions, then measure the resulting state. A photoreal world is not automatically a collision-valid or robot-safe training environment.

The portfolio's Qwen, Cosmos, GR00T and Marble framework belongs above and beside this orchestration. Model availability, revision, license, robot adaptation and actual connection state must be established per integration. Naming a model in the design does not establish a trained robot policy.

Reviewed landmarks: the v5 shared brief, `runtime/worker/service.py`, the planner-plan schema and Run API contract. No internal run artifacts or implementation files are included in this showcase.

## Compact workflow reference

```mermaid
flowchart LR
  P[Task prompt] --> V[Planner with versioned skill vocabulary]
  V --> G{Validate and register}
  G -->|Unsupported| N[Needs a new skill or refusal]
  G -->|Accepted| Q[Run queue]
  W[World and robot configuration] --> Q
  Q --> S[Simulation worker]
  S --> R[Run evidence and media]
  R --> U[Create, Workflows and My Duck]
  U -.-> H[Physical export and verification]
```
