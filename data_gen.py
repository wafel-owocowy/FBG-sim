# Program służący do generowania siatek do testowania metod identyfikacji

from time import time
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from sim import FBG
import matplotlib.pyplot as plt

def gen_results_csv(outfile: Path, grating: FBG, gen_range: tuple[float, float, float]):
    c = 299792458
    nano = 0.000000001
    result = ""

    for wavelength in np.linspace(start=gen_range[0], stop=gen_range[1], num=gen_range[2]):
        frequency = c / (wavelength * nano)
        reflection_db = grating.get_reflection_db(0.0000001, frequency)
        result += f"{wavelength:.4f},{reflection_db}\n"
    return (outfile, result)


if __name__ == "__main__":
    # zmienne i stałe
    nano = 0.000000001
    seed = 256
    base_refractive_index = 1.47
    max_refractive_index = 1.4701
    grating_length = 0.01

    result_paths = []
    gratings = []
    ranges = []
    random.seed(seed)
    grating = FBG(base_refractive_index, grating_length, 1555.004 * nano, max_refractive_index)
    #grating.grating_period = 5.18938 * 10e-6
    result = gen_results_csv(Path("test.csv"), grating , (1500,1600,101) )
    result[0].open("w").write(result[1])
    # losowo perturbowane siatki - 1555 nm
    '''
    random.seed(seed)
    for i in range(16):
        blocked_wavelength = 1555.004 * 0.000000001
        outfile = Path(f"data/1555-defects/perlin_1x_short{i:03d}.csv")
        if not outfile.exists():
            result_paths.append(outfile)
            gratings.append(FBG(base_refractive_index, grating_length, blocked_wavelength, max_refractive_index,
                                seed=random.randint(0, 2 ** 32 - 1),noise_type="perlin",noise_severity=1))
            ranges.append((1545,1565,0.02))
        else:
            random.randint(0, 2 ** 32 - 1)
    
    random.seed(seed)
    for i in range(16):
        blocked_wavelength = 1555.004 * 0.000000001
        outfile = Path(f"data/1555-defects/perlin_.5x_short{i:03d}.csv")
        if not outfile.exists():
            result_paths.append(outfile)
            gratings.append(FBG(base_refractive_index, grating_length, blocked_wavelength, max_refractive_index,
                                seed=random.randint(0, 2 ** 32 - 1),noise_type="perlin",noise_severity=0.5))
            ranges.append((1550,1650,0.02))
        else:
            random.randint(0, 2 ** 32 - 1)

    random.seed(seed)
    for i in range(16):
        blocked_wavelength = 1555.004 * 0.000000001
        outfile = Path(f"data/1555-defects/perlin_.1x_short{i:03d}.csv")
        if not outfile.exists():
            result_paths.append(outfile)
            gratings.append(FBG(base_refractive_index, grating_length, blocked_wavelength, max_refractive_index,
                                seed=random.randint(0, 2 ** 32 - 1),noise_type="perlin",noise_severity=0.1))
            ranges.append((1550,1650,0.02))
        else:
            random.randint(0, 2 ** 32 - 1)

    random.seed(seed)
    for i in range(16):
        blocked_wavelength = 1555.004 * 0.000000001
        outfile = Path(f"data/1555-defects/perlin_.05_short{i:03d}.csv")
        if not outfile.exists():
            result_paths.append(outfile)
            gratings.append(FBG(base_refractive_index, grating_length, blocked_wavelength, max_refractive_index,
                                seed=random.randint(0, 2 ** 32 - 1),noise_type="perlin",noise_severity=0.05))
            ranges.append((1550,1650,0.02))
        else:
            random.randint(0, 2 ** 32 - 1)
    
    random.seed(seed)
    for i in range(16):
        blocked_wavelength = 1555.004 * 0.000000001
        outfile = Path(f"data/1555-defects/perlin_0.01_short{i:03d}.csv")
        if not outfile.exists():
            result_paths.append(outfile)
            gratings.append(FBG(base_refractive_index, grating_length, blocked_wavelength, max_refractive_index,
                                seed=random.randint(0, 2 ** 32 - 1),noise_type="perlin",noise_severity=0.01))
            ranges.append((1550,1650,0.02))
        else:
            random.randint(0, 2 ** 32 - 1)

    random.seed(seed)
    for i in range(8):
        blocked_wavelength = random.uniform(1300, 1700)
        outfile = Path(f"data/different-blocked-frequencies/{i:03}.csv")
        if not outfile.exists():
            result_paths.append(outfile)
            gratings.append(
                FBG(base_refractive_index, grating_length, blocked_wavelength * 0.000000001, max_refractive_index,
                    random.randint(0, 2 ** 32 - 1)))
            ranges.append((round(blocked_wavelength - 5, 2), round(blocked_wavelength + 5, 2), 0.02))
    # wielowątkowa generacja wyników dla wcześniej wygenerowanych siatek
    for item in zip(result_paths, gratings, ranges):
        print(*item)
    print(len(result_paths), len(gratings), len(ranges))
    with ProcessPoolExecutor(max_workers=8) as executor:
        for result in executor.map(gen_results_csv, result_paths, gratings, ranges):
            print(result[0])
            result[0].open("w").write(result[1])
    '''