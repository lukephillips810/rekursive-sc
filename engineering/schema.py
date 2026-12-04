"""Dependency-free validator for the Run contract's limited JSON Schema vocabulary."""
import math
import re

def validate(value, schema, path='$'):
    kinds = {'object': dict, 'array': list, 'string': str, 'boolean': bool, 'null': type(None)}
    if 'type' in schema:
        allowed = schema['type'] if isinstance(schema['type'], list) else [schema['type']]
        def matches(kind):
            return type(value) in ((int,) if kind == 'integer' else (int, float)) and math.isfinite(value) if kind in ('integer', 'number') else isinstance(value, kinds[kind])
        if not any(matches(t) for t in allowed):
            raise ValueError(f'{path}: wrong type')
    if 'const' in schema and (type(value) != type(schema['const']) or value != schema['const']):
        raise ValueError(f'{path}: wrong constant')
    if 'enum' in schema and value not in schema['enum']:
        raise ValueError(f'{path}: unknown value')
    if isinstance(value, str):
        if len(value) > schema.get('maxLength', float('inf')) or 'pattern' in schema and not re.search(schema['pattern'], value):
            raise ValueError(f'{path}: invalid string')
    if type(value) in (int, float) and (not math.isfinite(value) or value < schema.get('minimum', -float('inf')) or value > schema.get('maximum', float('inf'))):
        raise ValueError(f'{path}: invalid number')
    if isinstance(value, dict):
        if any(key not in value for key in schema.get('required', [])):
            raise ValueError(f'{path}: missing required field')
        for key, item in value.items():
            validate(key, schema.get('propertyNames', {}), path)
            rule = schema.get('properties', {}).get(key, schema.get('additionalProperties', True))
            if rule is False:
                raise ValueError(f'{path}: unknown field {key}')
            if isinstance(rule, dict):
                validate(item, rule, f'{path}.{key}')
    if isinstance(value, list):
        if not schema.get('minItems', 0) <= len(value) <= schema.get('maxItems', float('inf')):
            raise ValueError(f'{path}: invalid length')
        for item in value:
            validate(item, schema.get('items', {}), path+'[]')
