#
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

"""Regression tests for #73. Set LIBCMARKDIR as for the GFM plugin."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from plugins.gfm import GFMReader


class TestMetadataBoundary(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / 'pages' / 'example.md'
        self.path.parent.mkdir()
        self.settings = {'PATH': directory.name, 'FORMATTED_FIELDS': []}

    def test_body_can_start_with_a_metadata_like_line(self):
        self.settings['GFM_METADATA_STOP_AT_BLANK_LINE'] = True
        reader = GFMReader(self.settings)
        for separator in ('', '  \t'):
            with self.subTest(separator=separator):
                self.path.write_text(
                    f'Title: Example\n{separator}\nNote: keep this\n\nMore text.',
                    encoding='utf-8')
                content, metadata = reader.read(self.path)
                self.assertEqual(metadata, {'title': 'Example', 'slug': 'example'})
                self.assertIn('<p>Note: keep this</p>', content)
                self.assertIn('<p>More text.</p>', content)

    def test_blank_lines_between_fields_still_work_by_default(self):
        self.path.write_text('Title: Example\n\nAuthor: Writer\n\nBody', encoding='utf-8')
        text, metadata = GFMReader(self.settings).read_source(self.path)
        self.assertEqual(metadata['author'], 'Writer')
        self.assertEqual(text, 'Body')

    def test_body_without_separator_keeps_its_first_line(self):
        self.settings['GFM_METADATA_STOP_AT_BLANK_LINE'] = True
        self.path.write_text('Title: Example\nFirst line\nSecond line', encoding='utf-8')
        text, metadata = GFMReader(self.settings).read_source(self.path)
        self.assertEqual(text, 'First line\nSecond line')
        self.assertEqual(metadata['title'], 'Example')
