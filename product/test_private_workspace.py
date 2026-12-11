import unittest
from io import BytesIO
from private_workspace import dispatch, THERMAL_PATH, FEATURE_PATH, HISTORY_PATH


class WorkspaceRoutes(unittest.TestCase):
    def setUp(self):
        self.calls = []
        def child(name):
            def app(env, start):
                self.calls.append((name, env))
                start('200 OK', [])
                return [name.encode()]
            return app
        self.app = dispatch(child('thermal'), child('charging'))

    def req(self, path, method='GET'):
        status = []
        env = dict(PATH_INFO=path, REQUEST_METHOD=method, HTTP_AUTHORIZATION='Bearer test', **{'wsgi.input':BytesIO(b'{}')})
        result = b''.join(self.app(env, lambda code, headers: status.append(code)))
        return status[0], result, env

    def test_home(self):
        s, b, _ = self.req('/')
        self.assertEqual(s, '200 OK')
        self.assertIn(b'href="/thermal"', b)
        self.assertIn(b'href="/charging"', b)
        self.assertFalse(self.calls)

    def test_thermal_page(self):
        s, b, env = self.req('/thermal')
        self.assertEqual((s, b), ('200 OK', b'thermal'))
        self.assertEqual(self.calls[0][1]['PATH_INFO'], '/')
        self.assertEqual(env['PATH_INFO'], '/thermal')

    def test_charging_page(self):
        self.assertEqual(self.req('/charging')[:2], ('200 OK', b'charging'))
        self.assertEqual(self.calls[0][1]['PATH_INFO'], '/')

    def test_thermal_api(self):
        s, b, env = self.req(THERMAL_PATH, 'POST')
        self.assertEqual((s, b), ('200 OK', b'thermal'))
        self.assertIs(self.calls[0][1], env)

    def test_charging_feature_api(self):
        self.assertEqual(self.req(FEATURE_PATH, 'POST')[:2], ('200 OK', b'charging'))

    def test_charging_history_api(self):
        s, b, env = self.req(HISTORY_PATH, 'POST')
        self.assertEqual((s, b), ('200 OK', b'charging'))
        self.assertIs(self.calls[0][1], env)

    def test_unknown(self):
        self.assertEqual(self.req('/api/research/unknown')[0], '404 Not Found')
        self.assertFalse(self.calls)

    def test_page_post(self):
        self.assertEqual(self.req('/thermal', 'POST')[0], '404 Not Found')
        self.assertFalse(self.calls)


if __name__ == '__main__':
    unittest.main()
