"""Capital ratios, endpoint attribution and reverse stresses. Dollars in USD billions."""
from dataclasses import dataclass
from itertools import product
from math import isfinite


@dataclass(frozen=True)
class Endpoint:
    pct: float
    rwa: float

    def __post_init__(self):
        if not isfinite(self.pct) or not isfinite(self.rwa) or self.rwa <= 0:
            raise ValueError("Capital ratio must be finite and RWA must be positive and finite.")

    @property
    def capital(self):
        return self.pct / 100 * self.rwa


def attribute(company, fed):
    """Company minus Fed, averaging both orders of replacing capital and RWA."""
    numerator = (company.capital - fed.capital) * (1 / company.rwa + 1 / fed.rwa) / 2
    denominator = (company.capital + fed.capital) * (1 / company.rwa - 1 / fed.rwa) / 2
    return numerator * 10000, denominator * 10000


def capital_gap_bounds(company, fed):
    """Extrema over the rounding boxes of the four published endpoint inputs."""
    gaps = []
    for offsets in product((-.05, .05), repeat=4):
        bank = Endpoint(company.pct + offsets[0], company.rwa + offsets[1])
        supervisor = Endpoint(fed.pct + offsets[2], fed.rwa + offsets[3])
        gaps.append(bank.capital - supervisor.capital)
    return min(gaps), max(gaps)


def scenario(endpoint, loss, rwa_growth_pct, threshold_pct):
    """Apply a net CET1 loss dollar for dollar and an independent RWA shock."""
    if not all(isfinite(x) for x in (loss, rwa_growth_pct, threshold_pct)):
        raise ValueError("Scenario inputs must be finite.")
    if loss < 0 or rwa_growth_pct <= -100 or not 0 < threshold_pct <= 100:
        raise ValueError("Use loss >= 0, RWA change > -100%, and a threshold in (0, 100].")
    rwa = endpoint.rwa * (1 + rwa_growth_pct / 100)
    capital = endpoint.capital - loss
    pct = 100 * capital / rwa
    margin = capital - threshold_pct / 100 * rwa
    return {"rwa_bn": rwa, "cet1_bn": capital, "cet1_pct": pct,
            "margin_bn": margin, "margin_bp": (pct - threshold_pct) * 100}
