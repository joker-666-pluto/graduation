from __future__ import annotations

from typing import Any

import tenseal as ts


class CKKSService:
    def __init__(
        self,
        poly_modulus_degree: int = 8192,
        coeff_mod_bit_sizes: list[int] | None = None,
        scale_power: int = 40,
    ) -> None:
        self.poly_modulus_degree = poly_modulus_degree
        self.coeff_mod_bit_sizes = coeff_mod_bit_sizes or [60, 40, 40, 60]
        self.scale_power = scale_power
        self._context: ts.Context | None = None

    def encrypt_number(self, value: float | int) -> Any:
        context = self._ensure_context()
        return ts.ckks_vector(context, [float(value)])

    def decrypt_number(self, ciphertext: Any) -> float:
        return float(ciphertext.decrypt()[0])

    def add_ciphertexts(self, ciphertext_a: Any, ciphertext_b: Any) -> Any:
        return ciphertext_a + ciphertext_b

    def encrypt_vector(self, values: list[float | int]) -> Any:
        context = self._ensure_context()
        return ts.ckks_vector(context, [float(value) for value in values])

    def decrypt_vector(self, ciphertext: Any) -> list[float]:
        return [float(value) for value in ciphertext.decrypt()]

    def add_vectors(self, vector_a: Any, vector_b: Any) -> Any:
        return vector_a + vector_b

    def describe_scheme(self) -> dict[str, int | str | list[int]]:
        self._ensure_context()
        return {
            "scheme": "CKKS",
            "library": "TenSEAL",
            "poly_modulus_degree": self.poly_modulus_degree,
            "coeff_mod_bit_sizes": self.coeff_mod_bit_sizes,
            "global_scale": 2**self.scale_power,
        }

    def _ensure_context(self) -> ts.Context:
        if self._context is not None:
            return self._context

        context = ts.context(
            ts.SCHEME_TYPE.CKKS,
            poly_modulus_degree=self.poly_modulus_degree,
            coeff_mod_bit_sizes=self.coeff_mod_bit_sizes,
        )
        context.global_scale = 2**self.scale_power
        self._context = context
        return context


he_service = CKKSService()
