from time import time
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from sim_2 import FBG
import matplotlib.pyplot as plt

def gen_results_csv(outfile: Path, grating: FBG, gen_range: tuple[float, float, float]):
    c = 299792458
    nano = 0.000000001
    result = ""

    for wavelength in np.linspace(start=gen_range[0], stop=gen_range[1], num=gen_range[2]):
        frequency = c / (wavelength * nano)
        reflection_db = grating.get_reflection_db(frequency)
        result += f"{wavelength:.4f},{reflection_db}\n"
    return (outfile, result)


if __name__ == "__main__":
    c = 299792458
    base_refractive_index = 1.47
    max_refractive_index = 1.4701
    grating_length = 0.001
    nano = 0.000000001
    blocked_wavelength = 1555.004 * 0.000000001
    step = 0.00000001
    seed = 100


    grating = FBG(base_refractive_index, grating_length,step)
    grating.add_grating(0,grating_length,max_refractive_index,blocked_wavelength/(base_refractive_index*2))
    print(grating.get_reflection_db(c / blocked_wavelength))
    # grating.grating_period = 5.18938 * 10e-6

    result_paths = []
    gratings = []
    ranges = []
    random.seed(seed)
    rng = np.random.default_rng(seed)
    for i in range(16):
        blocked_wavelength = 1555.004 * 0.000000001
        outfile = Path(f"data/1555-defects/gaussian-6x_{i:03d}.csv")
        if not outfile.exists():
            result_paths.append(outfile)
            grating = FBG(base_refractive_index, grating_length,step)
            grating.add_grating(0,grating_length,max_refractive_index,blocked_wavelength/(base_refractive_index*2))
            grating.add_noise_gaussian(rng.integers(0,1000000),1e-6)
            gratings.append(grating)
            ranges.append((1500, 1600, 5001))
        else:
            rng.integers(0,1000000)

    random.seed(seed)
    for i in range(16):
        blocked_wavelength = 1555.004 * 0.000000001
        outfile = Path(f"data/1555-defects/defaults_{i:03d}.csv")
        if not outfile.exists():
            result_paths.append(outfile)
            grating = FBG(base_refractive_index, grating_length,step)
            grating.add_grating(0,grating_length,max_refractive_index,blocked_wavelength/(base_refractive_index*2),seed=rng.integers(0,1000000))
            gratings.append(grating)
            ranges.append((1500, 1600, 5001))
        else:
            rng.integers(0,1000000)

    random.seed(seed)
    for i in range(8):
        blocked_wavelength = 1555.004 * 0.000000001
        outfile = Path(f"data/1555-defects/spacing_error_{i:03d}.csv")
        if not outfile.exists():
            result_paths.append(outfile)
            grating = FBG(base_refractive_index, grating_length, step)
            grating.add_grating(0, grating_length, max_refractive_index,
                                blocked_wavelength / (base_refractive_index * 2), seed=rng.integers(0, 1000000),amplitude_variation=0.0001)
            gratings.append(grating)
            ranges.append((1500, 1600, 5001))
        else:
            rng.integers(0, 1000000)

    # wielowątkowa generacja wyników dla wcześniej wygenerowanych siatek

    print(len(result_paths), len(gratings), len(ranges))
    with ProcessPoolExecutor(max_workers=8) as executor:
        for result in executor.map(gen_results_csv, result_paths, gratings, ranges):
            print(result[0])
            result[0].open("w").write(result[1])

