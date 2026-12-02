# Reviewer's targeted mutants for #4009 (fix-review seat): (name, old, new) on sysid.py.
MUTANTS = [
 ("CONST weight 2.0", "READING_NOISE_WEIGHT = 1.0", "READING_NOISE_WEIGHT = 2.0"),
 ("CONST weight 0.5", "READING_NOISE_WEIGHT = 1.0", "READING_NOISE_WEIGHT = 0.5"),
 ("CLAMP_DROP quantum floor", "read_var = max(float(np.var(error)), quantum_var)", "read_var = (float(np.var(error)))"),
 ("quantum_var 0", "quantum_var = float(steps.min()) ** 2 / 12.0 if steps.size else 0.0", "quantum_var = 0.0"),
 ("residual var dropped", "read_var = max(float(np.var(error)), quantum_var)", "read_var = quantum_var"),
 ("CMP_BOUND steps>=0", "steps = steps[steps > 0.0]", "steps = steps[steps >= 0.0]"),
 ("CMP_BOUND spread>=0", 'if spread > 0.0 else float("inf")', 'if spread >= 0.0 else float("inf")'),
 ("spread guard inf->0", 'if spread > 0.0 else float("inf")', 'if spread > 0.0 else 0.0'),
 ("RETURN_DEL attenuation", '    return READING_NOISE_WEIGHT * read_var / spread if spread > 0.0 else float("inf")', '    pass'),
 ("RETURN_DEL halfwidth", "    return spread + (noise_halfwidth or 0.0)", "    pass"),
 ("add deleted", "    return spread + (noise_halfwidth or 0.0)", "    return spread"),
 ("add into quadrature", "    return spread + (noise_halfwidth or 0.0)", "    return float(np.hypot(spread, noise_halfwidth or 0.0))"),
 ("gate drops 4th arg", "result.ua_told_halfwidth, result.ua_noise_halfwidth)", "result.ua_told_halfwidth)"),
 ("outcome publishes None", "ua_noise_halfwidth=_reading_noise_attenuation(rooms, error),", "ua_noise_halfwidth=None,"),
]
