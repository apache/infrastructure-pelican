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

import copy
import io
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import ezt

from plugins import asfdata


def render(text, metadata):
    template = ezt.Template(compress_whitespace=0)
    template.parse(text, base_format=ezt.FORMAT_HTML)
    output = io.StringIO()
    template.generate(output, metadata)
    return output.getvalue()


class NestedDataTest(unittest.TestCase):
    def test_inline_yaml(self):
        metadata = {}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, 'asfdata.yaml')
            path.write_text('site: {office: {name: East}}\npeople: [{role: {name: Chair}}]\n',
                            encoding='utf-8')
            config = {'data': str(path), 'metadata': metadata, 'debug': False}
            asfdata.config_read_data(SimpleNamespace(settings={'ASF_DATA': config}))

        text = '[site.office.name]: [for people][people.role.name][end]'
        self.assertEqual(render(text, metadata), 'East: Chair')

    def test_mapping_and_list_sequences(self):
        record = {'contact': {'office': {'name': 'R&D', 'open': False}}}
        for rows in ({'lab': record, 'count': 1}, [record, 'ignored']):
            with self.subTest(rows=rows):
                original = copy.deepcopy(rows)
                metadata = {}
                asfdata.process_sequence(metadata, 'places', {}, rows, False)
                self.assertEqual(metadata['places_size'], 1)
                if isinstance(rows, dict):
                    self.assertEqual(metadata['places'][0].key_id, 'lab')
                text = ('[for places][places.contact.office.name]'
                        '[if-any places.contact.office.open] open[else] closed[end][end]')
                self.assertEqual(render(text, metadata), 'R&amp;D closed')
                self.assertEqual('{places[0].contact[office][name]}'.format(**metadata), 'R&D')
                self.assertEqual(rows, original)

    def test_nested_lists_can_be_rendered_twice(self):
        data = [{'teams': [{'info': {'active': True, 'items': ['one', 'two']}}]}]
        original = copy.deepcopy(data)
        metadata = {}
        text = ('[for rows][for rows.teams][if-any rows.teams.info.active]'
                '[for rows.teams.info.items][rows.teams.info.items] [end][end][end][end]')
        for _ in range(2):
            asfdata.process_sequence(metadata, 'rows', {}, data, False)
            self.assertEqual(render(text, metadata), 'one two ')
            self.assertEqual(data, original)

    def test_dictionary_keeps_indexed_lookups(self):
        data = {'officers': {'chair': {'roster': {'name': 'Lee'}}}}
        metadata = {}
        asfdata.process_sequence(metadata, 'ci', {'dictionary': 'officers'}, data, False)
        self.assertEqual(render('[ci.chair.roster.name]', metadata), 'Lee')
        self.assertEqual('{ci[chair][roster][name]}'.format(**metadata), 'Lee')
        self.assertEqual(metadata['ci_size'], 1)
