import csv
from pathlib import Path

import matplotlib.pyplot as plt
from fbg_identification import Readings


if __name__ == '__main__':
    readings = Readings(Path("test.csv"))
    readings.plot_trace("test.svg")
