# Rekursive | A creative studio for standardized robots

**Describe a behavior, test it in a world, refine it and package it as a reusable robot skill.** Rekursive is the community and creative layer above robotics models, beginning with Microduck.

A project by **Luke Phillips and his co-founder at Atropos Labs**. [Portfolio demo](https://lukekphillips.com) · [Architecture](docs/architecture.md) · [Evidence and tradeoffs](docs/engineering.md)

![Rekursive's browser demo: a task prompt beside Microduck in a simulated apartment](media/browser-demo.jpg)

*Existing portfolio demo poster, retaining Preview and simulation labels. Microduck model imagery: Pollen Robotics, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). This unmodified screenshot is presented as a noncommercial portfolio illustration; it does not establish physical robot execution.*

## System overview

The studio brings together task planning, skill catalogs, world selection, workflow editing and Run evidence. A planner can propose only skills from a supplied vocabulary. Validation and registration happen before execution. One Run record connects queue state, simulation, media and measurements across the interface.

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

The dashed physical path is a separate acceptance boundary. A completed simulation or a convincing video does not certify a hardware-ready skill.

## Engineering focus

- **Typed planning:** bind steps to an exact vocabulary revision and reject unknown skills or unsupported targets.
- **One evidence record:** separate queue metadata from authoritative results so pages share the same Run.
- **Measured simulation:** retain falls, upright ratio, displacement and explicit task-success status.
- **Composable behavior:** use workflows, triggers and personalities above reusable skills.
- **Honest previews:** keep unsupported models, missing skills and unmeasured outcomes visible.

**Implementation foundation:** Python runtime, MuJoCo/mjlab simulation paths, SQLite job metadata, schema-validated contracts and a browser-facing studio. **Broader model framework:** Qwen3-VL-8B and Cosmos Reason 2 for perception/reasoning, Isaac GR00T N1.7 for action research, and World Labs Marble for generated worlds, as described in the confirmed portfolio. These model names describe the broader integration architecture, not proof that every model powers the pictured demo.

## Ownership and status

Luke and his co-founder are building the product and orchestration layer, not claiming authorship of upstream robot hardware, policies or foundation models. Pollen Robotics, NVIDIA, Alibaba/Qwen and World Labs retain their contributions and respective licenses. This repository includes documentation and approved portfolio media only; no model weights, robot meshes, private runs or application source.

Source inspection supports the planning and Run architecture described here. No simulation, paid training, model inference or physical hardware test was run for this publication. See [publication and media notes](docs/publication.md).
