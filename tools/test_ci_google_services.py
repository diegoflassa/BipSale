#!/usr/bin/env python3
"""Pins tools/ci_google_services.py: an unset secret still gives the build a file it accepts, a set one is checked and
written as it decodes, and a broken one stops the step with a description that never quotes it.

Run: python tools/test_ci_google_services.py
"""

import base64
import contextlib
import importlib.util
import io
import json
import os
import re
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("ci_google_services", os.path.join(HERE, "ci_google_services.py"))
gs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gs)

# Marks every fixture, so a test can prove the step's output never carries a byte of the secret.
MARKER = "fixture-marker-5d1c"
FIXTURE = {
    "project_info": {"project_number": "1", "project_id": MARKER},
    "client": [{"client_info": {"android_client_info": {"package_name": MARKER}}}],
}
FIXTURE_BYTES = json.dumps(FIXTURE).encode("utf-8")


def b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


class Run:
    """One run of the script with the secret set to [secret] (None: unset), into a fresh folder."""

    def __init__(self, secret):
        self.folder = tempfile.TemporaryDirectory()
        self.out = os.path.join(self.folder.name, "app", "google-services.json")
        env = {k: v for k, v in os.environ.items() if k != gs.ENV}
        if secret is not None:
            env[gs.ENV] = secret
        stdout = io.StringIO()
        with mock.patch.dict(os.environ, env, clear=True), contextlib.redirect_stdout(stdout):
            self.code = gs.main(["--out", self.out])
        self.stdout = stdout.getvalue()
        self.written = None
        if os.path.exists(self.out):
            with open(self.out, "rb") as written:
                self.written = written.read()
        self.folder.cleanup()


class UnsetSecretTest(unittest.TestCase):
    """The defect: an unset secret decoded to an empty file, and the plugin failed with 'Malformed root json'."""

    def assert_placeholder(self, run):
        self.assertEqual(0, run.code)
        self.assertIsNotNone(run.written)
        doc = json.loads(run.written.decode("utf-8"))
        self.assertIsInstance(doc, dict)
        self.assertIn("project_info", doc)
        packages = [c["client_info"]["android_client_info"]["package_name"] for c in doc["client"]]
        self.assertEqual([gs.PACKAGE], packages)
        self.assertIn("::notice", run.stdout)

    def test_an_unset_secret_writes_a_placeholder_the_plugin_accepts(self):
        self.assert_placeholder(Run(None))

    def test_a_blank_secret_is_unset(self):
        self.assert_placeholder(Run(""))
        self.assert_placeholder(Run(" \n"))

    def test_the_placeholder_has_the_shape_the_firebase_sdk_checks_and_no_real_key_prefix(self):
        client = json.loads(Run(None).written)["client"][0]
        key = client["api_key"][0]["current_key"]
        self.assertRegex(key, r"\AA[\w-]{38}\Z")
        self.assertFalse(key.startswith("AIza"))
        self.assertIn(":", client["client_info"]["mobilesdk_app_id"])

    def test_the_placeholder_package_is_the_apps_application_id(self):
        logic = os.path.join(HERE, "..", "build-logic", "src", "main", "java")
        with open(os.path.join(logic, "dev", "diegoflassa", "buildLogic", "Configuracoes.kt"), encoding="utf-8") as kt:
            constants = dict(re.findall(r'const val (\w+) = "([^"]*)"', kt.read()))
        application_id = re.sub(r"\$(\w+)", lambda m: constants[m.group(1)], constants["APPLICATION_ID"])
        self.assertEqual(gs.PACKAGE, application_id)
        with open(os.path.join(logic, "android-application-convention.gradle.kts"), encoding="utf-8") as script:
            convention = script.read()
        self.assertIn("applicationId = Configuracoes.APPLICATION_ID", convention)
        self.assertNotIn("applicationIdSuffix", convention)
        with open(os.path.join(HERE, "..", "app", "build.gradle.kts"), encoding="utf-8") as script:
            self.assertNotIn("applicationId", script.read())


class SetSecretTest(unittest.TestCase):

    def test_a_valid_secret_is_written_as_it_decodes(self):
        run = Run(b64(FIXTURE_BYTES))
        self.assertEqual(0, run.code)
        self.assertEqual(FIXTURE_BYTES, run.written)

    def test_line_breaks_in_the_secret_are_ignored(self):
        encoded = b64(FIXTURE_BYTES)
        wrapped = "\n".join(encoded[i:i + 76] for i in range(0, len(encoded), 76)) + "\n"
        self.assertEqual(FIXTURE_BYTES, Run(wrapped).written)

    def test_a_utf8_byte_order_mark_is_dropped(self):
        self.assertEqual(FIXTURE_BYTES, Run(b64(b"\xef\xbb\xbf" + FIXTURE_BYTES)).written)


class BrokenSecretTest(unittest.TestCase):
    """Each fails the step, writes nothing, says what the value holds and never quotes it."""

    def assert_refused(self, secret, says):
        run = Run(secret)
        self.assertEqual(1, run.code)
        self.assertIsNone(run.written)
        self.assertIn("::error", run.stdout)
        self.assertIn(says, run.stdout)
        self.assertNotIn(MARKER, run.stdout)
        self.assertNotIn(secret.strip(), run.stdout)

    def test_not_base64(self):
        self.assert_refused("not*base64*" + MARKER, "is not base64")

    def test_the_json_itself(self):
        self.assert_refused(FIXTURE_BYTES.decode("utf-8"), "is the JSON itself")

    def test_utf16_text(self):
        self.assert_refused(b64(json.dumps(FIXTURE).encode("utf-16")), "UTF-16")

    def test_encoded_twice(self):
        self.assert_refused(b64(b64(FIXTURE_BYTES).encode("ascii")), "encoded twice")

    def test_not_json(self):
        self.assert_refused(b64(("project_info " + MARKER).encode("utf-8")), "not JSON")

    def test_not_utf8(self):
        self.assert_refused(b64(b"\x80\x81" + MARKER.encode("ascii")), "not UTF-8")

    def test_json_that_is_not_an_object(self):
        self.assert_refused(b64(json.dumps([MARKER]).encode("utf-8")), "not an object")

    def test_an_object_without_a_client(self):
        self.assert_refused(b64(json.dumps({"project_info": MARKER}).encode("utf-8")), "without client")


if __name__ == "__main__":
    unittest.main()
