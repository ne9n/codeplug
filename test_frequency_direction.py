import csv
import io
import os
import tempfile
import unittest

from exporter import RadioFoundryExporter
from loader import load_fm38_csv


class FM38FrequencyDirectionTests(unittest.TestCase):
    def test_repeater_frequencies_map_to_radio_tx_rx(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "fm38.csv")
            with open(path, "w", newline="") as source:
                writer = csv.writer(source)
                writer.writerow([
                    "Output Freq", "Input Freq", "Offset", "Uplink Tone",
                    "Downlink Tone", "Call", "Location", "County", "State",
                    "Modes", "Digital Access",
                ])
                writer.writerow([
                    "145.110000", "144.51000", "-", "110.9", "110.9",
                    "W9CVA", "Meteor", "Sawyer", "Wisconsin", "FM AllStar", "",
                ])
                writer.writerow([
                    "440.300000", "445.30000", "+", "123.0", "123.0",
                    "WI9DX", "Washington Island", "Door", "Wisconsin",
                    "FM AllStar", "",
                ])

            repeaters = load_fm38_csv(path)

        self.assertEqual(len(repeaters), 2)
        self.assertEqual(repeaters[0].frequency_tx, 144.51)
        self.assertEqual(repeaters[0].frequency_rx, 145.11)
        self.assertAlmostEqual(repeaters[0].offset, -0.6)
        self.assertEqual(repeaters[1].frequency_tx, 445.3)
        self.assertEqual(repeaters[1].frequency_rx, 440.3)
        self.assertAlmostEqual(repeaters[1].offset, 5.0)

        exported = list(csv.DictReader(io.StringIO(
            RadioFoundryExporter(repeaters).to_csv()
        )))
        self.assertEqual(exported[0]["TX (MHz)"], "144.51000")
        self.assertEqual(exported[0]["RX (MHz)"], "145.11000")


if __name__ == "__main__":
    unittest.main()
