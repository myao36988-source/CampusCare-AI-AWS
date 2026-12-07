import json
import os
import unittest
from unittest.mock import patch
from botocore.exceptions import ClientError

import app

def event(path, payload):
    return {"path":path, "httpMethod":"POST", "body":json.dumps(payload)}

class ApiTests(unittest.TestCase):
    def setUp(self):
        os.environ["USE_MOCK"] = "true"
        os.environ.pop("BEDROCK_MODEL_ID", None)

    def call(self, path, payload):
        response = app.handler(event("/api/"+path, payload), None)
        return response["statusCode"], json.loads(response["body"])

    def test_all_features_return_explicit_mock(self):
        for name in ("severity", "weekly-plan", "advice", "resources"):
            with self.subTest(name=name):
                status, body = self.call(name, {"problem":"Overwhelmed by deadlines"})
                self.assertEqual(status, 200)
                self.assertTrue(body["mock"])
                self.assertTrue(body["response"])

    def test_chat_mock(self):
        status, body = self.call("chat", {"message":"I feel alone", "history":[]})
        self.assertEqual(status, 200)
        self.assertTrue(body["mock"])

    def test_real_mode_requires_model_without_mock_fallback(self):
        os.environ["USE_MOCK"] = "false"
        with patch.object(app, "mock_answer", side_effect=AssertionError("must not mock")):
            status, body = self.call("advice", {"problem":"Chemistry exam Friday"})
        self.assertEqual(status, 503)
        self.assertNotIn("mock", body)

    def test_converse_receives_student_context(self):
        from unittest.mock import Mock
        client = Mock()
        client.converse.return_value = {"output":{"message":{"content":[{"text":"Chemistry plan for Friday."}]}}}
        os.environ["USE_MOCK"] = "false"
        os.environ["BEDROCK_MODEL_ID"] = "test-model"
        with patch.object(app.boto3, "client", return_value=client):
            status, body = self.call("weekly-plan", {"problem":"Chemistry exam Friday", "academic":"30 minutes nightly"})
        self.assertEqual(status, 200)
        self.assertEqual(body["provider"], "amazon-bedrock")
        request = client.converse.call_args.kwargs
        self.assertEqual(request["modelId"], "test-model")
        self.assertIn("Chemistry exam Friday", request["messages"][0]["content"][0]["text"])
        self.assertIn("30 minutes nightly", request["messages"][0]["content"][0]["text"])

    def test_empty_bedrock_response_is_failure(self):
        from unittest.mock import Mock
        client = Mock()
        client.converse.return_value = {"output":{"message":{"content":[]}}}
        os.environ["USE_MOCK"] = "false"
        os.environ["BEDROCK_MODEL_ID"] = "test-model"
        with patch.object(app.boto3, "client", return_value=client), patch.object(app.logger, "exception"):
            status, body = self.call("advice", {"problem":"Chemistry exam Friday"})
        self.assertEqual(status, 502)
        self.assertNotIn("mock", body)

    def test_required_and_size_validation(self):
        self.assertEqual(self.call("severity", {"problem":" "})[0], 400)
        self.assertEqual(self.call("severity", {"problem":"x"*4001})[0], 400)

    def test_crisis_bypasses_model_and_mock(self):
        with patch.object(app, "call_bedrock", side_effect=AssertionError("must not call model")):
            status, body = self.call("severity", {"problem":"I might hurt myself"})
        self.assertEqual(status, 200)
        self.assertTrue(body["safety"])
        self.assertFalse(body["mock"])
        self.assertIn("emergency services", body["response"])

    def test_crisis_in_optional_context_bypasses_model(self):
        status, body = self.call("advice", {"problem":"Deadlines are piling up", "context":"I might hurt myself tonight"})
        self.assertEqual(status, 200)
        self.assertTrue(body["safety"])
        self.assertFalse(body["mock"])

    def test_crisis_in_chat_history_bypasses_model(self):
        status, body = self.call("chat", {"message":"Can we talk about classes?", "history":[{"role":"user","content":"I want to end my life"}]})
        self.assertEqual(status, 200)
        self.assertTrue(body["safety"])
        self.assertIn("emergency services", body["response"])

    def test_unknown_route(self):
        status, _ = self.call("other", {})
        self.assertEqual(status, 404)

    def test_invalid_json_and_non_object_body(self):
        self.assertEqual(app.handler({"path":"/api/chat", "body":"{"}, None)["statusCode"], 400)
        self.assertEqual(app.handler({"path":"/api/chat", "body":"[]"}, None)["statusCode"], 400)

    def test_chat_history_validation(self):
        status, _ = self.call("chat", {"message":"hello", "history":[{"role":"system","content":"bad"}]})
        self.assertEqual(status, 400)
        status, _ = self.call("chat", {"message":"hello", "history":[{"role":"user","content":"x"}]*13})
        self.assertEqual(status, 400)

    def test_bedrock_failure_is_not_silently_mocked(self):
        os.environ["USE_MOCK"] = "false"
        os.environ["BEDROCK_MODEL_ID"] = "verified-model-id"
        error = ClientError({"Error":{"Code":"ThrottlingException","Message":"busy"}}, "Converse")
        with patch.object(app, "call_bedrock", side_effect=error), patch.object(app.logger, "exception"):
            status, body = self.call("advice", {"problem":"Too much work"})
        self.assertEqual(status, 502)
        self.assertNotIn("mock", body)
        self.assertIn("AI service", body["error"])

    def test_chat_success_uses_response_contract(self):
        os.environ["USE_MOCK"] = "false"
        os.environ["BEDROCK_MODEL_ID"] = "verified-model-id"
        with patch.object(app, "call_bedrock", return_value="I hear you."):
            status, body = self.call("chat", {"message":"I feel stressed", "history":[]})
        self.assertEqual(status, 200)
        self.assertEqual(body["response"], "I hear you.")
        self.assertFalse(body["mock"])

if __name__ == "__main__":
    unittest.main()
