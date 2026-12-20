"""Offline checks for the fixed, read-only Tenants registry lookup."""
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_tenants_api_tag as check


class Response(io.BytesIO):
    def __init__(self, status, data, **headers):
        super().__init__(json.dumps(data).encode())
        self.status = status
        self.headers = headers

    def getheader(self, name):
        return self.headers.get(name)


def listing(*tags):
    return Response(200, {"name": "tenants-api", "tags": tags})


def missing():
    return Response(404, {"errors": [{"code": "MANIFEST_UNKNOWN"}]})


class RegistryLookupTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"REGISTRY_PULL_USERNAME": check.READER,
                                                   "REGISTRY_PULL_PASSWORD": "inert"}, clear=True))
        self.https = self.enterContext(patch.object(check.http.client, "HTTPSConnection"))
        self.client = self.https.return_value

    def test_only_authenticated_reads_of_the_fixed_target(self):
        self.client.getresponse.side_effect = [listing("8.2.1"), missing()]
        self.assertIn("Absent", check.lookup())
        self.assertEqual([("GET", "/v2/tenants-api/tags/list"), ("GET", "/v2/tenants-api/manifests/8.2.0")],
                         [call.args for call in self.client.request.call_args_list])
        for call in self.client.request.call_args_list:
            self.assertTrue(call.kwargs["headers"]["Authorization"].startswith("Basic "))
        for call in self.https.call_args_list:
            self.assertEqual(("registry.hexalith.com",), call.args)

    def test_wrong_identity_or_missing_password_stops_before_network(self):
        for env in ({"REGISTRY_PULL_USERNAME": "other"}, {"REGISTRY_PULL_PASSWORD": ""}):
            with patch.dict(os.environ, env), self.assertRaises(check.Inconclusive):
                check.lookup()
        self.https.assert_not_called()

    def test_refusals_and_redirects_stop_immediately(self):
        for status in (301, 401, 403, 404, 503):
            self.client.reset_mock()
            self.client.getresponse.side_effect = [Response(status, {})]
            with self.subTest(status=status), self.assertRaises(check.Inconclusive):
                check.lookup()
            self.client.request.assert_called_once()

    def test_missing_requires_consistent_evidence(self):
        for replies in ([listing("8.2.0"), missing()], [listing(), Response(404, {})],
                        [listing(), Response(403, {})], [listing(), Response(404, {"errors": []})],
                        [listing(), Response(200, {"schemaVersion": 2})]):
            self.client.getresponse.side_effect = replies
            with self.assertRaises(check.Inconclusive):
                check.lookup()

    def test_present_requires_matching_digest(self):
        data = {"schemaVersion": 2, "manifests": []}
        digest = "sha256:" + hashlib.sha256(json.dumps(data).encode()).hexdigest()
        for header in (None, "sha256:" + "0" * 64, digest):
            response = Response(200, data, **{"Docker-Content-Digest": header})
            self.client.getresponse.side_effect = [listing("8.2.0"), response]
            if header == digest:
                self.assertIn(digest, check.lookup())
            else:
                with self.assertRaises(check.Inconclusive):
                    check.lookup()


if __name__ == "__main__":
    unittest.main()
