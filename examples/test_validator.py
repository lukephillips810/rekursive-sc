import copy
import unittest
from validator import step_errors

VOCAB = {'skills': [{'id': 'move', 'args': {'speed': {'type':'number','min':0,'max':1,'required':True}, 'target':{'type':'target','required':True}}}, {'id':'route','args':{'targets':{'type':'target_list','required':True}}}]}
SCENE = {'bounds':[-2,2,-2,2], 'scene_objects':['marker'], 'named_points':['home'], 'balls':[], 'toys':[]}
def plan(**patch):
    return {'steps':[{'index':0,'skill':'move','args':{'speed':.5,'target':'home',**patch}}]}
class ValidatorTests(unittest.TestCase):
    def check(self,p): return step_errors(p,copy.deepcopy(VOCAB),copy.deepcopy(SCENE))
    def test_valid_named_object_and_coordinates(self):
        for target in ['home','marker',[1,1]]: self.assertEqual(self.check(plan(target=target)),[])
    def test_unknown_skill_arg_target_and_index(self):
        for p in [{'steps':[{'index':0,'skill':'missing','args':{}}]},plan(extra=1),plan(target='missing'),{'steps':[{'index':2,'skill':'move','args':{}}]}]: self.assertTrue(self.check(p))
    def test_nonfinite_bool_and_out_of_bounds_numbers(self):
        for value in [float('nan'),float('inf'),True,-1,2,'fast']: self.assertTrue(self.check(plan(speed=value)))
        for target in [[3,0],{'kind':'coordinates','xy_m':[True,0]}, {'kind':'coordinates','xy_m':1}]: self.assertTrue(self.check(plan(target=target)))
    def test_required_values_and_malformed_envelopes(self):
        for p in [None,{}, {'steps':[]},{'steps':[None]},{'steps':[{'args':None}]},{'steps':[{'index':0,'skill':'move','args':{}}]}]: self.assertTrue(self.check(p))
    def test_target_lists_and_explicit_type_support(self):
        self.assertEqual(self.check({'steps':[{'index':0,'skill':'route','args':{'targets':['home','marker']}}]}),[])
        self.assertTrue(self.check({'steps':[{'index':0,'skill':'route','args':{'targets':[]}}]}))
        vocab={'skills':[{'id':'custom','args':{'value':{'type':'unimplemented','required':True}}}]}
        self.assertTrue(step_errors({'steps':[{'index':0,'skill':'custom','args':{'value':1}}]},vocab,SCENE))
    def test_inputs_are_not_mutated(self):
        p=plan(target=[1,1]);before=copy.deepcopy(p);self.check(p);self.assertEqual(p,before)
if __name__=='__main__': unittest.main()
