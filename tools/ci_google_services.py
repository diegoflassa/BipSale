#!/usr/bin/env python3
"""Writes app/google-services.json for the CI job: from the GOOGLE_SERVICES_JSON_BASE64 secret, or a placeholder.

The CI job runs the unit tests, detekt, ktlint and Android lint. None of them talks to Firebase, but the
google-services plugin stops the Android build unless that file is a JSON object with a client for the app's id. The
step this replaces piped the secret through `base64 --decode` and checked nothing, so a secret that was never set came
out as an empty file and the build died minutes later with "Malformed root json".

  * Secret unset or blank (a fork's pull request, a Dependabot run, a repository where nobody set it): a placeholder
    is written, with ids that name no Firebase project, and a notice says so. The job runs; nothing reaches Firebase.
  * Secret set: it must decode to a JSON object holding `project_info` and `client`. Anything else stops the step with
    an error that says what the value holds instead - not base64, the JSON itself, UTF-16 text, base64 encoded twice,
    not JSON - and never prints any of it.

    python3 tools/ci_google_services.py               # writes app/google-services.json
    python3 tools/ci_google_services.py --out <path>

Pinned by tools/test_ci_google_services.py.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import json
import os
import re
import sys

ENV = "GOOGLE_SERVICES_JSON_BASE64"
DEFAULT_OUT = os.path.join("app", "google-services.json")

# The app's `applicationId`, Configuracoes.APPLICATION_ID in build-logic: the plugin looks for a client with this
# package name. No build type adds a suffix, so it is the only one.
PACKAGE = "dev.diegoflassa.bipsale"

# In the shape the Firebase SDK checks - an app id with colons, a 39-character key that starts with "A" - and naming no
# project. The key avoids the "AIza" prefix of a real one, so no secret scanner reads it as a leak.
PLACEHOLDER_KEY = "ACI-PLACEHOLDER-NAMES-NO-FIREBASE-KEY-0"
PLACEHOLDER = {
    "project_info": {
        "project_number": "000000000000",
        "project_id": "bipsale-ci-placeholder",
        "storage_bucket": "bipsale-ci-placeholder.appspot.com",
    },
    "client": [
        {
            "client_info": {
                "mobilesdk_app_id": "1:000000000000:android:0000000000000000",
                "android_client_info": {"package_name": PACKAGE},
            },
            "oauth_client": [],
            "api_key": [{"current_key": PLACEHOLDER_KEY}],
            "services": {"appinvite_service": {"other_platform_oauth_client": []}},
        }
    ],
    "configuration_version": "1",
}

_WHITESPACE = re.compile(r"\s+")
_UTF8_BOM = b"\xef\xbb\xbf"


class SecretError(Exception):
    """The secret is set and does not hold a google-services.json. The message says what it holds and never quotes it."""


def _b64(text: str) -> bytes:
    return base64.b64decode(_WHITESPACE.sub("", text), validate=True)


def _encoded_twice(text: str) -> bool:
    try:
        inner = _b64(text)
    except (binascii.Error, ValueError):
        return False
    return inner.lstrip(_UTF8_BOM + b" \t\r\n").startswith(b"{")


def decode(value: str) -> bytes:
    """The file the secret holds, without a UTF-8 byte-order mark; SecretError when it holds something else."""
    if value.lstrip().startswith("{"):
        raise SecretError("it is the JSON itself and not its base64: set it to the base64 of the file's bytes")
    try:
        raw = _b64(value)
    except (binascii.Error, ValueError):
        raise SecretError("it is not base64: set it to the base64 of the file's bytes") from None
    if not raw:
        raise SecretError("it decodes to nothing")
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        raise SecretError(
            "it decodes to UTF-16 text, which a Windows PowerShell 5 redirect writes: "
            "encode the bytes of the file as Firebase gave it"
        )
    if raw.startswith(_UTF8_BOM):
        raw = raw[len(_UTF8_BOM):]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise SecretError("it decodes to %d bytes that are not UTF-8 text" % len(raw)) from None
    try:
        doc = json.loads(text)
    except json.JSONDecodeError as error:
        if _encoded_twice(text):
            raise SecretError("it decodes to base64 text: the file was encoded twice") from None
        raise SecretError(
            "it decodes to %d bytes that are not JSON (%s at line %d, column %d)"
            % (len(raw), error.msg, error.lineno, error.colno)
        ) from None
    if not isinstance(doc, dict):
        raise SecretError("it decodes to JSON that is not an object")
    missing = [key for key in ("project_info", "client") if key not in doc]
    if missing:
        raise SecretError("it decodes to a JSON object without %s" % " or ".join(missing))
    return raw


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write google-services.json for a CI job.")
    parser.add_argument("--out", default=DEFAULT_OUT, help="where to write it (default: %(default)s)")
    args = parser.parse_args(argv)

    value = os.environ.get(ENV, "")
    if not value.strip():
        content = (json.dumps(PLACEHOLDER, indent=2) + "\n").encode("ascii")
        note = "::notice title=google-services.json::%s is not set, so a placeholder was written; " \
               "this job reaches no Firebase project." % ENV
    else:
        try:
            content = decode(value)
        except SecretError as error:
            print("::error title=google-services.json::%s is set, and %s." % (ENV, error))
            return 1
        note = "google-services.json written from %s." % ENV

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "wb") as out:
        out.write(content)
    print(note)
    return 0


if __name__ == "__main__":
    sys.exit(main())
