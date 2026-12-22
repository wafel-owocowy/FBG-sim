import math
import cmath
import numpy as np
import vnoise


class FBG:
    def __init__(self, base_refractive_index, length, step):
        self.length = length
        self.base_refractive_index = base_refractive_index
        self.step = step
        layer_count = np.ceil(length / step).astype(int)
        self.layers = np.full(layer_count, self.base_refractive_index, dtype=np.longdouble)

    def add_grating_dot(self, start, stop, max_refractive_index):
        start_index = max(np.floor(start / self.step).astype(int), 0)
        stop_index = min(np.ceil(stop / self.step).astype(int), len(self.layers) - 1)
        num_layers = stop_index - start_index
        for idx, val in np.ndenumerate(self.layers[start_index:stop_index]):
            self.layers[idx[0] + start_index] += np.sin(cmath.pi * (idx[0] / num_layers)) * abs(
                self.base_refractive_index - max_refractive_index)

    def add_noise_gaussian(self, seed, magnitude):
        rng = np.random.default_rng(seed)
        self.layers += rng.standard_normal((len(self.layers))) * magnitude

    def add_grating(self, start, stop, max_refractive_index, spacing, seed=None, spacing_error=0.001,
                    spacing_variation=0.001, amplitude_variation=0.001):
        dot_count = np.floor((stop - start) / spacing).astype(int)
        if seed is None:
            for i in range(dot_count):
                dot_start = start + i * spacing
                dot_stop = (start + (i + 1) * spacing + dot_start) / 2
                self.add_grating_dot(dot_start, dot_stop, max_refractive_index)
        else:
            rng = np.random.default_rng(seed)
            spacing += rng.standard_normal() * spacing_error * spacing
            for i in range(dot_count):
                dot_start = start + i + (rng.standard_normal() * spacing_variation) * spacing
                dot_stop = dot_start + (spacing / 2)
                refractive_index_variation = rng.standard_normal() * amplitude_variation * abs(
                    self.base_refractive_index - max_refractive_index)
                self.add_grating_dot(dot_start, dot_stop, max_refractive_index + refractive_index_variation)
        print(spacing,max_refractive_index,spacing * self.base_refractive_index * 2)

    def get_transfer_matrix(self, frequency):
        transfer_matrix = np.array([[1, 0], [0, 1]], dtype=np.complex128)
        c = 299792458

        for val in np.column_stack((self.layers[:-1], self.layers[1:])):
            n = val[0]
            n_plus_one = val[1]
            i_matrix = np.array([[n + n_plus_one, n - n_plus_one], [n - n_plus_one, n + n_plus_one]],
                                dtype=np.complex128) * (1 / (2 * n))
            m_matrix = np.array([[cmath.exp(1j * 2 * math.pi * frequency / c * n * self.step), 0],
                                 [0, cmath.exp(-1j * 2 * math.pi * frequency / c * n * self.step)]],
                                dtype=np.complex128)
            transfer_matrix @= i_matrix
            transfer_matrix @= m_matrix

        return transfer_matrix

    def get_reflection_db(self, frequency):
        transfer_matrix = self.get_transfer_matrix(frequency)
        return np.log10(np.abs(transfer_matrix[1, 0] / transfer_matrix[0, 0])) * 10


if __name__ == "__main__":
    # zmienne i stałe
    c = 299792458
    base_refractive_index = 1.47
    max_refractive_index = 1.4701
    grating_length = 0.01
    blocked_wavelength = 1555.004 * 0.000000001
    step = 0.00000005

    clean_FBG = FBG(base_refractive_index, grating_length, step)
    print(len(clean_FBG.layers))
    clean_FBG.add_grating(0.001, 0.002, max_refractive_index, blocked_wavelength / (base_refractive_index * 2))
    print(clean_FBG.get_reflection_db(5100000000))
    for i in range(-10, 10):
        wavelength = blocked_wavelength + (i * 0.000000001 * 0.01)
        print(clean_FBG.get_reflection_db(c / wavelength))
