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

## Worlds and model layer

The broader product combines generated visual environments with a physics representation and closed-loop policy evaluation: render observations, query a policy, apply actions, then measure the resulting state. A photoreal world is not automatically a collision-valid or robot-safe training environment.

The portfolio's Qwen, Cosmos, GR00T and Marble framework belongs above and beside this orchestration. Model availability, revision, license, robot adaptation and actual connection state must be established per integration. Naming a model in the design does not establish a trained robot policy.

Reviewed landmarks: the v5 shared brief, `runtime/worker/service.py`, the planner-plan schema and Run API contract. No internal run artifacts or implementation files are included in this showcase.
