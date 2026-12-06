"""Starter module demonstrating contract & negative testing in the ISE lab template."""


def pass_power_k(single_trial_success_rate: float, k: int) -> float:
    """Compute pass^k reliability assuming independent trials with rate p.

    Args:
        single_trial_success_rate: Probability in [0.0, 1.0].
        k: Positive number of consecutive trials (>= 1).

    Returns:
        Probability that all k trials succeed (p ** k).

    Raises:
        ValueError: If rate is outside [0.0, 1.0] or k < 1.
    """
    if not isinstance(k, int) or isinstance(k, bool) or k < 1:
        raise ValueError("k pozitif bir tam sayı (>= 1) olmalıdır.")
    if not (0.0 <= single_trial_success_rate <= 1.0):
        raise ValueError("Başarı olasılığı [0.0, 1.0] aralığında olmalıdır.")
    return single_trial_success_rate ** k
