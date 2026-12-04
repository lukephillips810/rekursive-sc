# Vocabulary-bound step validation

Checks supported skill arguments, required values, target membership, numeric limits, step order and scene bounds without executing a plan.

## Run

From this directory, use Python 3 and run `python -B -m unittest -v test_validator.py`. Standard library only.

## Adaptation

validator.py. Injected vocabulary and scene; omitted file reads, full JSON Schema validation, backend status and command-line source traversal. Hardened malformed step envelopes, numeric booleans/non-finite values, coordinate containers and unsupported argument types.

All test inputs are synthetic.

## Scope

Subset of step validation, not the complete planner contract or an execution permission gate. Vocabulary and scene are trusted caller-supplied contracts. No schema version/digest checks, model inference, robot control or physical validation.
