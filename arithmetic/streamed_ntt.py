"""Constant-operand NTT with in-place field butterflies and reusable scratch."""

from .ntt import PreparedFast, parameters, public_spectrum
from .narrow import _swap


class StreamedFast(PreparedFast):
    """Use O(n) circuit wires for each public n-bit product."""

    def __init__(self, width):
        super().__init__(width)
        self._peak = width

    @property
    def peak_width(self):
        return max(self._peak, self.width)

    def _xor_butterfly(self, a, b, output_a, output_b, p, twiddle, scratch, inverse):
        field = PreparedFast(scratch)
        if inverse:
            half = pow(2, -1, p)
            left = field.scale(field.modadd(a, b, p), half, p)
            right = field.scale(field.modsub(a, b, p), pow(twiddle * 2, -1, p), p)
        else:
            weighted = field.scale(b, twiddle, p)
            left = field.modadd(a, weighted, p)
            right = field.modsub(a, weighted, p)
        forward = list(field.gates)
        field.copy(left, output_a)
        field.copy(right, output_b)
        field.gates.extend(reversed(forward))
        return field.width, field.gates

    def _transform(self, words, p, root, spare, scratch):
        length = len(words)
        bits = length.bit_length() - 1
        words = [words[int(f'{i:0{bits}b}'[::-1], 2)] for i in range(length)]
        width = scratch
        gates = []
        size = 2
        while size <= length:
            for offset in range(0, length, size):
                for j in range(size // 2):
                    a = words[offset+j]
                    b = words[offset+j+size//2]
                    twiddle = pow(root, j*length//size, p)
                    fw, forward = self._xor_butterfly(
                        a, b, *spare, p, twiddle, scratch, inverse=False,
                    )
                    bw, backward = self._xor_butterfly(
                        a, b, *spare, p, twiddle, scratch, inverse=True,
                    )
                    width = max(width, fw, bw)
                    gates.extend(forward)
                    gates.extend(_swap(a, spare[0]))
                    gates.extend(_swap(b, spare[1]))
                    gates.extend(backward)
            size *= 2
        return width, gates, words

    def constant_mul(self, a, value, width):
        n = max(len(a), width)
        if not value or value.bit_count() == 1:
            shift = value.bit_length() - 1
            if not value:
                return [None] * (2 * n)
            return ([None] * shift + list(a) + [None] * (2 * n))[:2*n]
        chunk = n.bit_length()
        count = (n+chunk-1)//chunk
        L, p, root = parameters(count, chunk)
        k = p.bit_length()

        def register(size):
            return [self.fresh() for _ in range(size)]

        result = register(2*n)
        A, C = ([register(k) for _ in range(L)] for _ in range(2))
        spare = register(k), register(k)
        scratch = self.width
        start = len(self.gates)
        for i, word in enumerate(A):
            self.copy(a[i*chunk:(i+1)*chunk], word)

        aw, transform, spectrum = self._transform(A, p, root, spare, scratch)
        self.gates.extend(transform)
        peak = aw
        public = public_spectrum(value, count, chunk, L, p, root)
        inv_length = pow(L, -1, p)
        for source, target, constant in zip(spectrum, C, public):
            field = PreparedFast(scratch)
            product = field.scale(source, constant * inv_length % p, p)
            forward = list(field.gates)
            field.copy(product, target)
            self.gates.extend(field.gates)
            self.gates.extend(reversed(forward))
            peak = max(peak, field.width)

        cw, transform, coefficients = self._transform(C, p, pow(root, -1, p), spare, scratch)
        self.gates.extend(transform)
        carry = PreparedFast(scratch)
        product = carry.carry_product(coefficients[:2*count-1], chunk, n)
        self.gates.extend(carry.gates)
        forward = self.gates[start:]
        self.copy(product, result)
        self.gates.extend(reversed(forward))
        # All wires beyond result returned to zero. Allow the next product to reuse them.
        self._peak = max(self.peak_width, peak, cw, carry.width)
        self.width = result[-1] + 1
        return result
