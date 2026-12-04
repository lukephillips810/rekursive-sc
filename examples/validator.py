"""Pure vocabulary and scene checks adapted from Rekursive. Never executes a plan.
The caller supplies trusted vocabulary/scene contracts. This is not the full plan schema validator.
"""
import math


def _finite_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def normalize_target(value, scene):
    """Shared model plans use a scene name string or an [x, y] pair; the Template planner uses objects."""
    if isinstance(value, str):
        kind = "scene_object" if value in scene["scene_objects"] else "named_point"
        return {"kind": kind, "name": value}
    if isinstance(value, list) and len(value) == 2 and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in value):
        return {"kind": "coordinates", "xy_m": [float(value[0]), float(value[1])]}
    return value


def _target_errors(target, where, scene):
    target = normalize_target(target, scene)
    if not isinstance(target, dict):
        return [f"{where}: missing target"]
    kind = target.get("kind")
    if kind == "scene_object":
        return [] if target.get("name") in scene["scene_objects"] else [f"{where}: unknown scene object {target.get('name')}"]
    if kind == "named_point":
        return [] if target.get("name") in scene["named_points"] else [f"{where}: unknown named point {target.get('name')}"]
    if kind == "coordinates":
        xy = target.get("xy_m") or []
        x0, x1, y0, y1 = scene["bounds"]
        ok = isinstance(xy, list) and len(xy) == 2 and all(_finite_number(v) for v in xy) and x0 <= xy[0] <= x1 and y0 <= xy[1] <= y1
        return [] if ok else [f"{where}: coordinates outside scene bounds"]
    if kind == "self":
        return []
    return [f"{where}: unknown target kind"]


def step_errors(plan, vocab, scene):
    """Vocabulary and scene checks, mirroring agent-executor.js validatePlanSteps."""
    if not isinstance(plan, dict) or not isinstance(plan.get("steps"), list) or not 1 <= len(plan["steps"]) <= 16:
        return ["plan must contain 1 to 16 steps"]
    if any(not isinstance(step, dict) or not isinstance(step.get("args"), dict) for step in plan["steps"]):
        return ["each step and its args must be objects"]
    skills = {s["id"]: s for s in vocab["skills"]}
    errors = []
    for i, step in enumerate(plan.get("steps", [])):
        where = f"step {i}"
        skill = skills.get(step.get("skill"))
        if type(step.get("index")) is not int or step.get("index") != i:
            errors.append(f"{where}: index mismatch")
        if not skill:
            errors.append(f"{where}: unknown skill {step.get('skill')}")
            continue
        args = dict(step.get("args") or {})
        for key, spec in skill["args"].items():
            if key in args and spec["type"] == "target":
                args[key] = normalize_target(args[key], scene)
            if key in args and spec["type"] == "target_list" and isinstance(args[key], list):
                args[key] = [normalize_target(v, scene) for v in args[key]]
        for key in args:
            if key not in skill["args"]:
                errors.append(f"{where}: unknown arg {key}")
        for key, spec in skill["args"].items():
            if key not in args:
                if spec.get("required"):
                    errors.append(f"{where}: missing {key}")
                continue
            value = args[key]
            if spec["type"] not in ("number", "enum", "target", "target_list"):
                errors.append(f"{where}: unsupported argument type")
                continue
            if spec["type"] == "number" and (not _finite_number(value) or value < spec["min"] or value > spec["max"]):
                errors.append(f"{where}: {key} out of bounds")
            if spec["type"] == "enum" and value not in spec["values"]:
                errors.append(f"{where}: {key} invalid")
            if spec["type"] == "target":
                errors += _target_errors(value, f"{where} {key}", scene)
            if spec["type"] == "target_list":
                if not isinstance(value, list) or not 1 <= len(value) <= 12:
                    errors.append(f"{where}: {key} must list 1 to 12 targets")
                else:
                    for j, t in enumerate(value):
                        errors += _target_errors(t, f"{where} {key}[{j}]", scene)
        if step["skill"] in ("dribble_to", "kick"):
            ball = args.get("ball") or {}
            if not isinstance(ball, dict) or ball.get("kind") != "scene_object" or ball.get("name") not in scene["balls"]:
                errors.append(f"{where}: {step['skill']} needs a ball")
        if step["skill"] == "pick_up":
            obj = args.get("object") or {}
            if not isinstance(obj, dict) or obj.get("kind") != "scene_object" or obj.get("name") not in scene["toys"]:
                errors.append(f"{where}: pick_up needs a toy box")
    return errors

