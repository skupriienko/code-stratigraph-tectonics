#![forbid(unsafe_code)]
//! Zero-dependency Rust core for geological and materials-science code analysis.

/// Classify a file's geological stratum by days since last commit.
pub fn classify_stratum(age_days: f64) -> &'static str {
    if age_days <= 30.0 {
        "HOLOCENE"
    } else if age_days <= 180.0 {
        "PLEISTOCENE"
    } else if age_days <= 365.0 {
        "MIOCENE"
    } else {
        "ARCHEAN"
    }
}

/// Compute Miner's rule cumulative fatigue damage D = sum(n_i / (C * S_i^-m)).
pub fn miner_fatigue_damage(cycles: &[(f64, f64)], c_const: f64, slope_m: f64) -> f64 {
    if c_const <= 0.0 || !c_const.is_finite() {
        return 0.0;
    }
    let mut damage = 0.0;
    for &(n_cycles, stress) in cycles {
        if n_cycles > 0.0 && stress > 0.0 && n_cycles.is_finite() && stress.is_finite() {
            let n_fail = c_const * stress.powf(-slope_m);
            if n_fail > 0.0 && n_fail.is_finite() {
                damage += n_cycles / n_fail;
            }
        }
    }
    damage
}

/// Compute tectonic shear-stress ratio across a module boundary.
pub fn tectonic_shear_stress(cross_commits: usize, total_commits: usize) -> f64 {
    if total_commits == 0 {
        return 0.0;
    }
    (cross_commits as f64) / (total_commits as f64)
}

/// Compute CodeTopo coupling elevation = (fan_in * fan_out) + churn.
pub fn codetopo_elevation(fan_in: usize, fan_out: usize, churn: usize) -> f64 {
    ((fan_in.saturating_mul(fan_out)) as f64) + (churn as f64)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_classify_stratum_bands() {
        assert_eq!(classify_stratum(5.0), "HOLOCENE");
        assert_eq!(classify_stratum(90.0), "PLEISTOCENE");
        assert_eq!(classify_stratum(250.0), "MIOCENE");
        assert_eq!(classify_stratum(500.0), "ARCHEAN");
    }

    #[test]
    fn test_miner_fatigue_damage_basquin() {
        // C = 1000, m = 2.0, stress = 10 -> N_f = 1000 * 0.01 = 10; n = 5 -> D = 0.5
        let d = miner_fatigue_damage(&[(5.0, 10.0)], 1000.0, 2.0);
        assert!((d - 0.5).abs() < 1e-9);
    }

    #[test]
    fn test_tectonic_shear_and_codetopo() {
        assert!((tectonic_shear_stress(3, 10) - 0.3).abs() < 1e-9);
        assert_eq!(tectonic_shear_stress(0, 0), 0.0);
        assert!((codetopo_elevation(4, 5, 12) - 32.0).abs() < 1e-9);
    }
}
