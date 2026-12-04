"""Typed workflow validation with an explicit caller-supplied registry."""
import math

PORTS = {'text','motion_plan','motion_clip','policy_onnx','joint_targets','camera_frames','scene_mjcf','world_variant','metrics','explanation','robot_pack','skill_id'}


def validate(graph, options, adapters=()):
    errors, reasons, statuses = [], [], {}
    if not isinstance(graph, dict) or graph.get('schema_version') != 1:
        return {'valid': False, 'runnable': False, 'summary': 'Invalid', 'errors': ['Expected workflow schema_version 1'], 'reasons': [], 'nodes': {}}
    nodes, edges = graph.get('nodes'), graph.get('edges')
    if not isinstance(nodes, list) or not 1 <= len(nodes) <= 100 or not isinstance(edges, list) or len(edges) > 300:
        return {'valid': False, 'runnable': False, 'summary': 'Invalid', 'errors': ['Use 1 to 100 nodes and at most 300 edges'], 'reasons': [], 'nodes': {}}
    by_id, ports, incoming, adjacent = {}, {}, set(), {}
    for node in nodes:
        if not isinstance(node, dict) or not isinstance(node.get('id'), str) or not node['id'] or node['id'] in by_id:
            errors.append('Node ids must be unique nonempty strings'); continue
        key = node['id']; by_id[key] = node; adjacent[key] = []
        if node.get('kind') == 'safety':
            tilt = node.get('max_tilt_deg')
            if type(tilt) not in (int, float) or not math.isfinite(tilt) or not 0 < tilt <= 180:
                errors.append(key+': safety tilt must be finite in (0, 180] degrees')
            if node.get('bounds_source') != 'microduck.robot_walk.xml':
                errors.append(key+': safety bounds must use the allowlisted robot XML')
            if graph.get('robot') != 'microduck': errors.append(key+': safety bounds support Microduck only')
            ports[key] = (['metrics'], ['metrics']); statuses[key] = 'Unconnected'
            reasons.append(key+': safety configuration only; no per-step policy stop callback')
            continue
        if node.get('kind') == 'loop':
            rate = node.get('rate_hz')
            if type(rate) not in (int, float) or not math.isfinite(rate) or not 0 < rate <= 50:
                errors.append(key+': loop requires a finite fixed rate in (0, 50] Hz')
            kind = node.get('port_type')
            if kind not in PORTS: errors.append(key+': unknown loop port type')
            ports[key] = ([kind], [kind]); statuses[key] = 'Unconnected'
            reasons.append(key+': loop scheduling is graph structure only, not executed by this validator')
            continue
        option_id = node.get('option')
        option = options.get(option_id) if isinstance(option_id, str) else None
        if not option:
            errors.append(key+': unknown slot option '+str(node.get('option'))); continue
        statuses[key] = option['status']; ports[key] = (option['inputs'], option['outputs'])
        if graph.get('robot') not in option['robots']:
            errors.append(key+': option does not support robot '+str(graph.get('robot')))
        if any(p not in PORTS for p in sum(ports[key], [])):
            errors.append(key+': registry contains unknown port types')
        if option['status'] != 'Real': reasons.append(key+': '+option['status']+' '+(option.get('blocked_by') or 'integration unavailable'))
        elif node['option'] not in adapters: reasons.append(key+': Real capability, workflow adapter not connected')
    for edge in edges:
        if not isinstance(edge, dict): errors.append('Edge must be an object'); continue
        source, target, port = edge.get('from'), edge.get('to'), edge.get('type')
        if not all(isinstance(x, str) for x in (source, target, port)) or source not in ports or target not in ports:
            errors.append('Edge references unknown node'); continue
        if port not in ports[source][1] or port not in ports[target][0]:
            errors.append(str(source)+' to '+str(target)+': port type mismatch'); continue
        if (target, port) in incoming: errors.append(target+': duplicate input '+port)
        incoming.add((target, port))
        if by_id[target].get('kind') != 'loop': adjacent[source].append(target)
    for key, (inputs, _) in ports.items():
        external = by_id[key].get('inputs', {})
        if not isinstance(external, dict): errors.append(key+': inputs must be an object'); external = {}
        # Only literal text can be supplied externally. Artifact paths are never trusted.
        for port in external:
            if port != 'text' or port not in inputs or not isinstance(external[port], str) or not 1 <= len(external[port]) <= 800:
                errors.append(key+': only bounded text literals are allowed')
        for port in inputs:
            if (key, port) in incoming and port in external: errors.append(key+': input cannot be both literal and connected')
            if (key, port) not in incoming and port not in external: errors.append(key+': required input '+str(port)+' is missing')
    visited, active, order = set(), set(), []
    def visit(key):
        if key in active: errors.append('Cycle requires an explicit fixed-rate loop'); return
        if key in visited: return
        active.add(key)
        for target in adjacent[key]: visit(target)
        active.remove(key); visited.add(key); order.append(key)
    for key in by_id: visit(key)
    return {'valid': not errors, 'runnable': not errors and not reasons, 'summary': 'Invalid' if errors else 'Plan only' if reasons else 'Real', 'errors': list(dict.fromkeys(errors)), 'reasons': list(dict.fromkeys(reasons)), 'nodes': statuses, 'order': order[::-1]}
