"""Every committed painting and studio matches its schema.
Run from painting/: docker compose run --rm painting python -m unittest discover -s tools"""

import json
import unittest
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]


class ContractsTest(unittest.TestCase):
    def check(self, schema, files):
        schema = json.loads((ROOT / schema).read_text())
        for f in files:
            with self.subTest(f=f.name):
                jsonschema.validate(json.loads(f.read_text()), schema)

    def test_paintings(self):
        self.check("contracts/pal/pal.schema.json", [*ROOT.glob("baseline/*/*.pal.json"), *ROOT.glob("paintings/*/*.pal.json"),
                                                     *ROOT.glob("docs/*.pal.json")])

    def test_studios(self):
        self.check("contracts/studio/studio-1.schema.json", [*ROOT.glob("contracts/studio/*.studio.json"),
                                                             *ROOT.parent.glob("environment/capture/studios/*.studio.json")])


if __name__ == "__main__":
    unittest.main()
