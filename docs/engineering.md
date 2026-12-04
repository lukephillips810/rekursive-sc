# Evidence, tradeoffs and limitations

## A shared Run prevents contradictory product states

Without one authoritative result record, Create can say completed while a skill card has no measurements and a workflow shows an unrelated clip. Rekursive joins the plan, robot, world, media and metrics through a Run. SQLite tracks queue mechanics; it does not become a competing result database.

## Physics and task evaluation answer different questions

The Run contract includes duration, falls, upright ratio, distance, drift and success. Falls count threshold crossings on the measured timeline. Upright ratio measures samples satisfying the height and tilt thresholds. Drift is net planar displacement, not target-tracking error. Task success stays null until a task-specific evaluator exists.

Those distinctions matter: a moving robot may be falling, a completed renderer may contain a failed task, and a visually convincing clip may not match the relevant policy revision. VLM interpretation is advisory beside measured state, not a substitute for it.

## Catalog composition before open-ended generation

Restricting a planner to known skills makes behavior easier to inspect and validate. It also limits coverage. When no skill fits, the correct result is a missing-skill state or refusal. Training is a separate job with its own resources and acceptance criteria, not an automatic consequence of a fluent prompt.

## Simulation does not certify physical transfer

Hardware introduces actuator limits, sensing errors, contact differences and environment variation. Exporting a package is distinct from running it safely on a physical robot. Stronger hardware claims require version-matched physical evidence.

## Reproducible evidence

A useful result needs the robot, world, policy revision, parameters and evaluator alongside its replay. I want a failed attempt to remain inspectable, not disappear when a retry succeeds. For physical transfer, we need the same version discipline plus hardware measurements under explicit operating limits.
