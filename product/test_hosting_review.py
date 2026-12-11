import unittest
from check_hosting_review import blockers


def approved():
    return {'schema':'healthcar.hosting_review.v1','public_model_hosting_approved':True,
            'components':{'thermal':{'hosted_inference_approved':True,
                'hosted_inference_evidence':'test fixture, not real approval','attribution_reviewed':True}}}


class HostingGateTests(unittest.TestCase):
    def test_default_deny(self):
        self.assertTrue(blockers({},'thermal','hosted_inference'))
    def test_bad_component(self):
        self.assertTrue(blockers(approved(),'charging','hosted_inference'))
    def test_global_gate(self):
        p=approved();p['public_model_hosting_approved']=False
        self.assertTrue(blockers(p,'thermal','hosted_inference'))
    def test_no_implicit_redistribution(self):
        self.assertTrue(blockers(approved(),'thermal','model_redistribution'))
    def test_truthy_not_approval(self):
        p=approved();p['components']['thermal']['hosted_inference_approved']='true'
        self.assertTrue(blockers(p,'thermal','hosted_inference'))
    def test_no_evidence(self):
        p=approved();p['components']['thermal']['hosted_inference_evidence']=' '
        self.assertTrue(blockers(p,'thermal','hosted_inference'))
    def test_attribution(self):
        p=approved();p['components']['thermal']['attribution_reviewed']=False
        self.assertTrue(blockers(p,'thermal','hosted_inference'))
    def test_documented_review(self):
        self.assertEqual(blockers(approved(),'thermal','hosted_inference'),[])


if __name__=='__main__': unittest.main()
