# Rekursive | A creative studio for standardized robots

Rekursive is a creative studio for standardized robots from Atropos Labs. It gives robot owners and behavior creators a common workflow: describe a move, test it in a world, refine its timing and behavior, and package it as a reusable skill. Microduck is the starting platform; the gallery also includes the newer Sprout browser simulator.

[Product gallery](docs/gallery.md) · [Architecture](docs/architecture.md) · [Evidence and tradeoffs](docs/engineering.md)

![Rekursive's browser demo: a task prompt beside Microduck in a simulated apartment](media/browser-demo.jpg)

*Microduck in the browser simulation. Robot imagery: Pollen Robotics, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).*

[View all screenshots and demos →](docs/gallery.md)

## The product premise

Standardized robot bodies make behavior easier to reproduce and compare. Rekursive builds the creative layer above the model and simulation stack: a place to inspect a motion, compose skills, shape a personality and share a package with its lineage and evidence. The goal is for a creator to work with behavior rather than repeatedly assemble robotics infrastructure.

Skills are the reusable units; workflows arrange them; personalities add preferences, triggers and rules. Worlds provide the test context, and a shared Run record preserves what actually happened. The community direction centers on video, remix lineage and version-matched simulation or physical evidence.

## System overview

The studio brings together task planning, skill catalogs, world selection, workflow editing and Run evidence. A planner can propose only skills from a supplied vocabulary. Validation and registration happen before execution. One Run record connects queue state, simulation, media and measurements across the interface.

![Rekursive architecture: components, workflow and execution boundaries](media/architecture.png)

[Explore the architecture and interface contracts →](docs/architecture.md)

The execution boundary is explicit: plan registration precedes queue submission, and physical transfer has a separate acceptance process.

## Engineering focus

- **Typed planning:** bind steps to an exact vocabulary revision and reject unknown skills or unsupported targets.
- **One evidence record:** separate queue metadata from authoritative results so pages share the same Run.
- **Measured simulation:** retain falls, upright ratio, displacement and explicit task-success status.
- **Composable behavior:** use workflows, triggers and personalities above reusable skills.
- **Explicit execution states:** distinguish missing skills, queued work, completed rendering and evaluated task outcomes.

**Implementation foundation:** Python runtime, MuJoCo/mjlab simulation paths, SQLite job metadata, schema-validated contracts and a browser-facing studio. **Broader model framework:** Qwen3-VL-8B and Cosmos Reason 2 for perception/reasoning, Isaac GR00T N1.7 for action research, and World Labs Marble for generated worlds. The model layer is a broader integration framework; the pictured demo does not exercise every provider.

## Code example

[Vocabulary-bound step validator](examples/README.md) demonstrates required arguments, supported skills, numeric limits and scene targets. The example includes synthetic tests and runs locally without credentials or external services. The full application remains private.

## Current scope

The local planning and Run pipeline includes vocabulary validation, registered plans, queued simulation work, replay media and measured state. The model layer and physical transfer are separate integration tracks. A completed simulation is not a hardware validation, and task success stays unknown until a task-specific evaluator supplies evidence.

The studio and orchestration layer build on work from Pollen Robotics, NVIDIA, Alibaba/Qwen, World Labs and the simulation community. [Credits and model references](docs/credits.md).
