"""Synthetic behavior/failure cases; no model, simulator or robot required."""
import copy
import json
import multiprocessing
from pathlib import Path
import tempfile
import unittest
from graph import validate
from planner import canonical_sha256, vocabulary_errors, check_step
from journal import locked, commit, read_locked
from schema import validate as validate_schema

OPTIONS = {
    'planner': {'status': 'Real', 'robots': ['microduck'], 'inputs': ['text'], 'outputs': ['motion_plan']},
    'preview': {'status': 'Real', 'robots': ['microduck'], 'inputs': ['motion_plan'], 'outputs': ['metrics']},
}
GRAPH = {'schema_version': 1, 'robot': 'microduck', 'nodes': [
    {'id': 'a', 'option': 'planner', 'inputs': {'text': 'Inspect a synthetic move'}},
    {'id': 'b', 'option': 'preview'}], 'edges': [{'from': 'a', 'to': 'b', 'type': 'motion_plan'}]}
VOCAB = {'schema_version': 1, 'id': 'synthetic', 'revision': 1, 'robot': 'microduck', 'skills': [
    {'id': 'move.test', 'kind': 'browser_twin_skill', 'status': 'Untested', 'args': {
        'speed': {'type': 'number', 'min': 0, 'max': 1}, 'target': {'type': 'target'}}}]}
STEP = {'skill': 'move.test', 'args': {'speed': 0.2, 'target': 'marker'}, 'rationale': 'Approach the synthetic marker'}
CONTEXT = {'scene_objects': ['marker']}
SCHEMA = {'type': 'object', 'required': ['id', 'updated_at', 'counter'], 'additionalProperties': False,
          'properties': {'id': {'type': 'string'}, 'updated_at': {'type': 'string'}, 'counter': {'type': 'integer', 'minimum': 0}}}
RECORD = {'id': 'synthetic-run', 'updated_at': '2026-01-01T00:00:00Z', 'counter': 0}

def increment(directory):
    path = Path(directory)
    with locked(path):
        record = read_locked(path, SCHEMA)
        record['counter'] += 1
        commit(path, record, SCHEMA)

class GraphTests(unittest.TestCase):
    def test_adapter_gate_and_order(self):
        self.assertEqual(validate(GRAPH, OPTIONS)['summary'], 'Plan only')
        result = validate(GRAPH, OPTIONS, OPTIONS)
        self.assertTrue(result['runnable'])
        self.assertEqual(result['order'], ['a', 'b'])
    def test_unknown_option_and_robot(self):
        for field, value in [('option', 'missing')]:
            graph = copy.deepcopy(GRAPH); graph['nodes'][0][field] = value
            self.assertFalse(validate(graph, OPTIONS)['valid'])
        graph = copy.deepcopy(GRAPH); graph['robot'] = 'other'
        self.assertFalse(validate(graph, OPTIONS)['valid'])
    def test_duplicate_and_missing_input(self):
        graph = copy.deepcopy(GRAPH); graph['edges'] *= 2
        self.assertFalse(validate(graph, OPTIONS)['valid'])
        graph['edges'] = []
        self.assertFalse(validate(graph, OPTIONS)['valid'])
    def test_artifact_literal_rejected(self):
        graph = copy.deepcopy(GRAPH); graph['nodes'][1]['inputs'] = {'motion_plan': 'synthetic.json'}
        self.assertFalse(validate(graph, OPTIONS)['valid'])
    def test_cycle_rejected(self):
        options = {'pass': {'status': 'Real', 'robots': ['microduck'], 'inputs': ['metrics'], 'outputs': ['metrics']}}
        graph = {'schema_version': 1, 'robot': 'microduck', 'nodes': [{'id': x, 'option': 'pass'} for x in ['a', 'b']],
                 'edges': [{'from': 'a', 'to': 'b', 'type': 'metrics'}, {'from': 'b', 'to': 'a', 'type': 'metrics'}]}
        self.assertIn('Cycle requires an explicit fixed-rate loop', validate(graph, options)['errors'])
        graph['nodes'][0] = {'id': 'a', 'kind': 'loop', 'port_type': 'metrics', 'rate_hz': 10}
        result = validate(graph, options, ['pass'])
        self.assertTrue(result['valid']); self.assertFalse(result['runnable'])
    def test_safety_configuration_is_not_execution(self):
        graph = copy.deepcopy(GRAPH)
        graph['nodes'].append({'id': 'c', 'kind': 'safety', 'max_tilt_deg': 30, 'bounds_source': 'microduck.robot_walk.xml'})
        graph['edges'].append({'from': 'b', 'to': 'c', 'type': 'metrics'})
        self.assertTrue(validate(graph, OPTIONS)['valid'])
        self.assertFalse(validate(graph, OPTIONS, OPTIONS)['runnable'])
        graph['nodes'][2]['max_tilt_deg'] = float('nan')
        self.assertFalse(validate(graph, OPTIONS)['valid'])

class PlannerTests(unittest.TestCase):
    def run_step(self, step=STEP, vocab=VOCAB):
        return check_step(step, {s['id']: s for s in vocab['skills']}, CONTEXT)
    def test_valid_vocabulary_and_target(self):
        self.assertEqual(vocabulary_errors(VOCAB), [])
        errors, targets = self.run_step()
        self.assertEqual(errors, []); self.assertEqual(targets, [{'kind': 'scene_object', 'name': 'marker'}])
    def test_duplicate_vocabulary(self):
        vocab = copy.deepcopy(VOCAB); vocab['skills'] *= 2
        self.assertTrue(vocabulary_errors(vocab))
    def test_finite_bounded_number(self):
        for value in [True, float('nan'), float('inf'), -0.1, 1.1]:
            with self.subTest(value=value):
                step = copy.deepcopy(STEP); step['args']['speed'] = value
                self.assertTrue(self.run_step(step)[0])
    def test_unknown_missing_and_extra_arguments(self):
        for args in [{}, {'speed': 0.2, 'target': 'unknown'}, {**STEP['args'], 'extra': 1}]:
            self.assertTrue(self.run_step({**STEP, 'args': args})[0])
        self.assertTrue(self.run_step({**STEP, 'skill': 'unknown'})[0])
    def test_blocked_skill(self):
        for status in ['Blocked', 'Unconnected']:
            vocab = copy.deepcopy(VOCAB); vocab['skills'][0]['status'] = status
            self.assertTrue(self.run_step(vocab=vocab)[0])
    def test_finite_coordinates_are_not_collision_checks(self):
        errors, targets = self.run_step({**STEP, 'args': {'speed': 0.2, 'target': [1000, -1000]}})
        self.assertFalse(errors); self.assertEqual(targets[0]['kind'], 'coordinates')
    def test_canonical_hash(self):
        self.assertEqual(canonical_sha256({'a': 1, 'b': 2}), canonical_sha256({'b': 2, 'a': 1}))
        self.assertNotEqual(canonical_sha256({'a': 1}), canonical_sha256({'a': 2}))

class JournalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / RECORD['id']; self.path.mkdir()
        with locked(self.path): commit(self.path, RECORD, SCHEMA)
    def test_snapshot_recovery(self):
        (self.path/'run.json').write_text('{}')
        with locked(self.path): self.assertEqual(read_locked(self.path, SCHEMA), RECORD)
        self.assertEqual(json.loads((self.path/'run.json').read_text()), RECORD)
    def test_incomplete_event_preserved(self):
        with (self.path/'history.jsonl').open('a') as f: f.write('{"partial":')
        with locked(self.path):
            self.assertEqual(read_locked(self.path, SCHEMA), RECORD)
            commit(self.path, {**RECORD, 'counter': 1}, SCHEMA)
            self.assertEqual(read_locked(self.path, SCHEMA)['counter'], 1)
        self.assertIn('{"partial":', (self.path/'history.jsonl').read_text())
    def test_schema_failure_does_not_append(self):
        before = (self.path/'history.jsonl').read_bytes()
        with locked(self.path), self.assertRaises(ValueError): commit(self.path, {**RECORD, 'counter': True}, SCHEMA)
        self.assertEqual(before, (self.path/'history.jsonl').read_bytes())
    def test_history_identity_mismatch_ignored(self):
        with locked(self.path):
            commit(self.path, {**RECORD, 'id': 'other'}, SCHEMA)
            self.assertEqual(read_locked(self.path, SCHEMA), RECORD)
    def test_symlink_rejected(self):
        (self.path/'run.json').unlink(); (self.path/'run.json').symlink_to(self.path/'history.jsonl')
        with self.assertRaises(ValueError):
            with locked(self.path): pass
    def test_processes_serialize_updates(self):
        ctx = multiprocessing.get_context('spawn')
        processes = [ctx.Process(target=increment, args=(str(self.path),)) for _ in range(4)]
        for process in processes: process.start()
        for process in processes:
            process.join(10)
            if process.is_alive(): process.terminate(); process.join(); self.fail('Worker timed out')
            self.assertEqual(process.exitcode, 0)
        with locked(self.path): self.assertEqual(read_locked(self.path, SCHEMA)['counter'], 4)
    def test_limited_schema_rejects_bad_values(self):
        for value in [-1, True, float('nan'), 1.5]:
            with self.assertRaises(ValueError): validate_schema({**RECORD, 'counter': value}, SCHEMA)
        with self.assertRaises(ValueError): validate_schema({**RECORD, 'unknown': 1}, SCHEMA)

if __name__ == '__main__': unittest.main()
