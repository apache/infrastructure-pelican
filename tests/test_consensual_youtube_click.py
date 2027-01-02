# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
#


"""Regression test for the click handler of the consent-only YouTube player."""
import ast
import json
from pathlib import Path
import shutil
import subprocess
import unittest


SOURCE = Path(__file__).resolve().parents[1] / "plugins" / "consensual_youtube.py"
NODE = shutil.which("node")


@unittest.skipUnless(NODE, "Node.js is needed to exercise the inline JavaScript")
class VideoConsentClickTests(unittest.TestCase):
    def test_click_on_notice_uses_container_id_and_video_id(self):
        module = ast.parse(SOURCE.read_text(encoding="utf-8"))
        script = next(
            ast.literal_eval(node.value)
            for node in module.body
            if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "JS_SCRIPT"
                    for target in node.targets)
        )

        # Execute the actual embedded script against only the DOM surface it uses.
        # The player is replaced before clicks, so no request to YouTube is made.
        harness = """
const vm = require("node:vm");
const assert = require("node:assert/strict");
let clickHandler;
const played = [];
const container = {
    id: "custom-player",
    attributes: {youtube_id: {value: "abc123"}},
    addEventListener(type, fn) {
        assert.equal(type, "click");
        clickHandler = fn;
    }
};
const notice = {id: "", attributes: {}};
const sandbox = {
    document: {
        querySelectorAll(selector) {
            assert.equal(selector, ".yt-container");
            return [container];
        }
    }
};
vm.createContext(sandbox);
vm.runInContext(SOURCE_SCRIPT, sandbox);
sandbox.startPlayer = (...args) => played.push(args);

// Merely registering the handler must not start a player.
assert.deepEqual(played, []);
// The event bubbles from either the notice or the surrounding container.
clickHandler({target: notice, currentTarget: container});
clickHandler({target: container, currentTarget: container});
assert.deepEqual(played, [
    ["custom-player", "abc123"],
    ["custom-player", "abc123"]
]);
"""
        result = subprocess.run(
            [NODE, "-e", "const SOURCE_SCRIPT = " + json.dumps(script) + ";\n" + harness],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
