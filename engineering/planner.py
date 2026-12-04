"""Vocabulary and step semantics. Call after structural schema validation."""
import hashlib
import json
import math
import re

ID = re.compile(r'^[a-z0-9][a-z0-9._-]{1,80}$')
ARG_TYPES = {'number', 'integer', 'string', 'enum', 'target', 'target_list', 'boolean'}
SKILL_KINDS = {'official_policy_command', 'browser_twin_skill', 'stabilized_primitive', 'trained_onnx_tracker', 'hub_skill', 'task_family'}
STATUSES = {'Real', 'Untested', 'Blocked', 'Unconnected'}
# Untested skills may be planned; the caller decides whether to run them and must label them.
PLANNABLE = {'Real', 'Untested'}


def canonical_sha256(document):
    return hashlib.sha256(json.dumps(document, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def vocabulary_errors(vocabulary):
    errors = []
    if not isinstance(vocabulary, dict):
        return ['vocabulary must be an object']
    for key in ('schema_version', 'id', 'revision', 'robot', 'skills'):
        if key not in vocabulary:
            errors.append('vocabulary missing ' + key)
    if errors:
        return errors
    if vocabulary['schema_version'] != 1 or vocabulary['robot'] != 'microduck':
        errors.append('vocabulary must be schema_version 1 for microduck')
    skills = vocabulary['skills']
    if not isinstance(skills, list) or not 1 <= len(skills) <= 256:
        return errors + ['vocabulary skills must hold 1 to 256 entries']
    seen = set()
    for skill in skills:
        sid = skill.get('id') if isinstance(skill, dict) else None
        if not isinstance(sid, str) or not ID.match(sid) or sid in seen:
            errors.append('invalid or duplicate skill id %r' % (sid,))
            continue
        seen.add(sid)
        if skill.get('kind') not in SKILL_KINDS:
            errors.append(sid + ': unknown kind')
        if skill.get('status') not in STATUSES:
            errors.append(sid + ': unknown status')
        args = skill.get('args')
        if not isinstance(args, dict) or len(args) > 12:
            errors.append(sid + ': args must be an object of at most 12 entries')
            continue
        for name, spec in args.items():
            if not isinstance(spec, dict) or spec.get('type') not in ARG_TYPES:
                errors.append('%s.%s: unknown arg type' % (sid, name))
            elif spec['type'] == 'enum' and not spec.get('values'):
                errors.append('%s.%s: enum needs values' % (sid, name))
    return errors


def _target_ok(value, scene_names):
    if isinstance(value, str):
        return value in scene_names
    return (isinstance(value, list) and len(value) == 2
            and all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in value))


def _target_record(value, objects):
    if isinstance(value, str):
        return {'kind': 'scene_object' if value in objects else 'named_point', 'name': value}
    return {'kind': 'coordinates', 'xy_m': [float(value[0]), float(value[1])]}


def check_step(step, skills, context):
    """Return (errors, targets) for one raw model step."""
    errors, targets = [], []
    if not isinstance(step, dict):
        return ['step must be an object'], targets
    sid = step.get('skill')
    skill = skills.get(sid) if isinstance(sid, str) else None
    if skill is None:
        return ['unknown skill %r' % (sid,)], targets
    if skill['status'] not in PLANNABLE:
        errors.append('%s is %s and cannot run' % (sid, skill['status']))
    args = step.get('args', {})
    if not isinstance(args, dict):
        return errors + [sid + ': args must be an object'], targets
    objects = set(context.get('scene_objects', []))
    scene_names = objects | set(context.get('named_points', []))
    for name in args:
        if name not in skill['args']:
            errors.append('%s: unknown arg %r' % (sid, name))
    for name, spec in skill['args'].items():
        if name not in args:
            if spec.get('required', True):
                errors.append('%s: missing arg %s' % (sid, name))
            continue
        value, kind = args[name], spec['type']
        if kind in ('number', 'integer'):
            bad_type = isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value)
            if bad_type or (kind == 'integer' and value != int(value)):
                errors.append('%s.%s: expected %s' % (sid, name, kind))
            elif ('min' in spec and value < spec['min']) or ('max' in spec and value > spec['max']):
                errors.append('%s.%s=%s outside [%s, %s]' % (sid, name, value, spec.get('min'), spec.get('max')))
        elif kind == 'boolean' and not isinstance(value, bool):
            errors.append('%s.%s: expected boolean' % (sid, name))
        elif kind == 'string' and (not isinstance(value, str) or len(value) > 120):
            errors.append('%s.%s: expected short string' % (sid, name))
        elif kind == 'enum' and value not in spec.get('values', []):
            errors.append('%s.%s=%r not in %s' % (sid, name, value, spec.get('values')))
        elif kind == 'target':
            if _target_ok(value, scene_names):
                targets.append(_target_record(value, objects))
            else:
                errors.append('%s.%s=%r is not a scene target' % (sid, name, value))
        elif kind == 'target_list':
            if not isinstance(value, list) or not 1 <= len(value) <= 8 or not all(_target_ok(v, scene_names) for v in value):
                errors.append('%s.%s: expected 1 to 8 scene targets' % (sid, name))
            else:
                targets.extend(_target_record(v, objects) for v in value)
    rationale = step.get('rationale')
    if not isinstance(rationale, str) or not 3 <= len(rationale.strip()) <= 200 or '\n' in rationale.strip():
        errors.append(sid + ': rationale must be one line of 3 to 200 characters')
    return errors, targets[:8]
