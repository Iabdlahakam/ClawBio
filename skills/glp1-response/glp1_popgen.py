"""glp1_popgen.py: effect-allele frequencies across gnomAD groups, frequency ratios with 95% CIs, Hardy-Weinberg expectations.

Everything is computed from the saved, dated gnomAD fixture and the verified curation. Nothing is fetched, and nothing here says
how well anyone responds to a drug: an allele frequency is a population fact (stated in every output).

Method, so a reader can check it by hand:

* Frequency of the EFFECT allele = ac / an, or (an - ac) / an when the effect allele is the reference allele (the fixture holds
  alternate-allele counts). Exome or genome, whichever has the larger allele number for that variant and group; never summed.
* Interval for a frequency: Wilson score (Wilson 1927), 95%.
* Ratio of two frequencies (Middle Eastern over another group): Katz log method, SE(log RR) = sqrt(1/a1 - 1/n1 + 1/a2 - 1/n2),
  95% CI = RR * exp(+-1.959964 * SE). It treats alleles as independent draws; a zero count, or a frequency of exactly 1,
  gives no interval (no continuity correction is applied silently).
* Hardy-Weinberg exact test (Wigginton, Cutler & Abecasis 2005, Am J Hum Genet 76:887): two-sided, conditional on the allele
  counts; the p-value is the summed probability of every heterozygote count no more probable under HWE than the observed one.
  Genotype counts come from gnomAD's alternate allele count, allele number and alternate-homozygote count: people = an / 2,
  hets = ac - 2 * hom, reference homozygotes = people - hets - hom. The test is symmetric in the two alleles, so it does not
  depend on which one is the effect allele. A low p flags a departure from HWE; it does not say why.
* Hardy-Weinberg expectation from p: non-carrier (1-p)^2, heterozygote 2p(1-p), homozygote p^2, carrier 1-(1-p)^2. The observed
  alternate-allele homozygote count from gnomAD is shown beside the expected count when the effect allele is the alternate allele.

Public surface: analyse, effect_counts, frequency_ratio, wilson, hwe, hwe_exact, genotype_counts, direction_text, discovery_assumption, write_csv,
forest_figure, figure_footnote, GROUPS, ASSUMPTIONS
"""

from __future__ import annotations

import csv
import io
import math
from pathlib import Path

from glp1_fixtures import POP_LABELS
from glp1_sources import claim_value

Z95 = 1.959963984540054
REFERENCE = "mid"
# "remaining" is gnomAD's residual bucket, not a population, so it is left out of every comparison.
GROUPS = ["mid", "nfe", "fin", "sas", "eas", "afr", "amr", "asj", "ami"]

_TICKS = [0.05, 0.1, 0.2, 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 5, 10, 20, 50, 100]
_TICKS_WIDE = [0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100]      # for panels spanning more than a factor of 8

ASSUMPTIONS_FIXED = {
    "hwe_test": ("Hardy-Weinberg exact test (Wigginton, Cutler & Abecasis 2005), two-sided, on genotype counts derived from the "
                 "gnomAD allele count, allele number and alternate-homozygote count. A small p-value means the observed genotype "
                 "counts depart from Hardy-Weinberg proportions; it does not say why (population substructure within the group, a "
                 "genotyping or calling artefact, and other causes are all possible). Every variant-by-group test is reported "
                 "with no multiple-testing correction; read the p-values against that."),
    "hwe": ("Hardy-Weinberg equilibrium: the carrier and genotype proportions are expected values computed from the allele "
            "frequency (random mating, no selection, no population substructure). They are not observed genotype counts; the "
            "observed homozygote count from gnomAD is shown beside the expected one where the fixture holds it."),
    "not_response": ("Allele frequency is not clinical response. How common an allele is says nothing about how well a person "
                     "with it responds to a drug, and a carrier proportion is not a response rate."),
    "mid_label": ("The gnomAD Middle Eastern group is a genetic-ancestry label assigned by gnomAD, not a claim about Arab or "
                  "Gulf populations. The group is small for some variants (see the allele number, an)."),
    "intervals": ("Intervals treat allele counts as independent binomial draws: Wilson score for a frequency, the Katz log "
                  "method for a ratio. They reflect sampling error only, not ancestry mismatch or batch effects."),
    "source": ("Counts come from gnomAD v4 genomes or exomes, whichever has the larger allele number for that variant and "
               "group, never summed; the source used is listed for every row."),
}
ASSUMPTIONS = list(ASSUMPTIONS_FIXED.values())


# --- statistics ---------------------------------------------------------------------------------------------------------

def _count(x, name: str) -> float:
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError(f"{name} must be a finite number, got {x!r}")
    return x


def _check(a, n, name: str) -> None:
    _count(a, f"{name} allele count")
    _count(n, f"{name} allele number")
    if n <= 0 or a < 0 or a > n:
        raise ValueError(f"{name}: need 0 <= allele count <= allele number and allele number > 0, got {a}/{n}")


def wilson(a: int, n: int) -> tuple[float, float]:
    _check(a, n, "frequency")
    p = a / n
    denom = 1 + Z95 ** 2 / n
    centre = (p + Z95 ** 2 / (2 * n)) / denom
    half = Z95 * math.sqrt(p * (1 - p) / n + Z95 ** 2 / (4 * n ** 2)) / denom
    # the Wilson limits are exactly 0 for a = 0 and exactly 1 for a = n; floating point leaves 1e-17 of noise there
    return (0.0 if a == 0 else max(0.0, centre - half)), (1.0 if a == n else min(1.0, centre + half))


def frequency_ratio(a1: int, n1: int, a2: int, n2: int) -> dict:
    """(a1/n1) / (a2/n2) with a Katz log 95% CI. No interval when either count is zero."""
    _check(a1, n1, "numerator")
    _check(a2, n2, "denominator")
    if a1 == 0 or a2 == 0:
        return {"ratio": None if a2 == 0 else 0.0, "lo": None, "hi": None, "estimable": False, "note": "zero_allele_count"}
    if a1 == n1 or a2 == n2:
        # SE(log RR) is 0 when a frequency is exactly 1: the log method would print a zero-width, falsely confident interval
        return {"ratio": (a1 / n1) / (a2 / n2), "lo": None, "hi": None, "estimable": False, "note": "frequency_of_one"}
    ratio = (a1 / n1) / (a2 / n2)
    se = math.sqrt(1 / a1 - 1 / n1 + 1 / a2 - 1 / n2)
    return {"ratio": ratio, "lo": ratio * math.exp(-Z95 * se), "hi": ratio * math.exp(Z95 * se), "estimable": True, "note": ""}


def hwe(p) -> dict:
    """Expected genotype proportions under Hardy-Weinberg for an allele of frequency p."""
    if isinstance(p, bool) or not isinstance(p, (int, float)) or not math.isfinite(p) or not 0.0 <= p <= 1.0:
        raise ValueError(f"allele frequency must be a finite number in [0, 1], got {p!r}")
    q = 1.0 - p
    return {"non_carrier": q * q, "het": 2 * p * q, "hom": p * p, "carrier": 1.0 - q * q}


def genotype_counts(ac_alt, an, hom_alt) -> dict | None:
    """Diploid genotype counts from allele count, allele number and alt-homozygote count; None when they cannot be derived or are
    inconsistent (no homozygote count, odd allele number, more homozygote alleles than alleles)."""
    if ac_alt is None or an is None or hom_alt is None:
        return None
    if an <= 0 or an % 2 or hom_alt < 0 or ac_alt < 0 or ac_alt > an or 2 * hom_alt > ac_alt:
        return None
    n = an // 2
    het = ac_alt - 2 * hom_alt
    ref_hom = n - het - hom_alt
    if ref_hom < 0:
        return None
    return {"n": n, "ref_hom": ref_hom, "het": het, "alt_hom": hom_alt}


def hwe_exact(n_aa, n_ab, n_bb) -> float | None:
    """Two-sided exact Hardy-Weinberg p-value (Wigginton et al. 2005) from genotype counts; None when there are no samples."""
    for name, x in (("n_aa", n_aa), ("n_ab", n_ab), ("n_bb", n_bb)):
        if isinstance(x, bool) or not isinstance(x, int) or x < 0:
            raise ValueError(f"{name} must be a non-negative integer, got {x!r}")
    n = n_aa + n_ab + n_bb
    if n == 0:
        return None
    n_a, n_b = 2 * n_aa + n_ab, 2 * n_bb + n_ab
    rare = min(n_a, n_b)
    mid = int(rare * (2 * n - rare) / (2 * n))
    if mid % 2 != rare % 2:
        mid += 1
    probs = [0.0] * (rare + 1)            # relative probabilities, 1.0 at the mode; normalised at the end
    probs[mid] = 1.0
    total = 1.0
    hets, homr = mid, (rare - mid) // 2
    homc = n - hets - homr
    while hets > 1:
        probs[hets - 2] = probs[hets] * hets * (hets - 1) / (4.0 * (homr + 1) * (homc + 1))
        total += probs[hets - 2]
        hets, homr, homc = hets - 2, homr + 1, homc + 1
    hets, homr = mid, (rare - mid) // 2
    homc = n - hets - homr
    while hets <= rare - 2:
        probs[hets + 2] = probs[hets] * 4.0 * homr * homc / ((hets + 2.0) * (hets + 1.0))
        total += probs[hets + 2]
        hets, homr, homc = hets + 2, homr - 1, homc - 1
    observed = probs[n_ab]
    return min(1.0, sum(p for p in probs if p <= observed * (1 + 1e-9)) / total)


# --- counts from the fixture ----------------------------------------------------------------------------------------------

def effect_counts(fx: dict, variant: dict, pop: str) -> dict | None:
    """Effect-allele count and allele number for one group, or None when the group is absent from both sources (never 0)."""
    eff, ref, alt = variant["effect_allele"], variant["ref"], variant["alt"]
    if eff not in (ref, alt):
        raise ValueError(f"{variant['rsid']}: effect allele {eff} is neither ref {ref} nor alt {alt}")
    best = None
    for source in ("genome", "exome"):
        block = fx["variants"][variant["rsid"]].get(source)
        c = (block or {}).get("populations", {}).get(pop)
        if c and c["an"] and (best is None or c["an"] > best[1]["an"]):
            best = (source, c)
    if best is None:
        return None
    source, c = best
    return {"source": source, "ac": c["ac"] if eff == alt else c["an"] - c["ac"], "an": c["an"], "ac_alt": c["ac"],
            "hom_observed": c.get("hom") if eff == alt else None, "hom_alt": c.get("hom")}


def direction_text(variant: dict) -> str:
    """What carrying the effect allele does, from the SIGN of the verified published effect (never typed by hand)."""
    value = claim_value(variant["effect"].get("value"))
    if value is None:
        return "direction withheld (source value unverified)"
    kind = variant["outcome_kind"]
    if kind == "weight":
        return "greater weight loss" if value < 0 else "less weight loss"
    if kind == "hba1c":
        return "smaller HbA1c reduction (lower response)" if value > 0 else "greater HbA1c reduction (higher response)"
    tirz = " (tirzepatide)" if variant.get("drug_scope") == ["tirzepatide"] else ""
    return f"{'higher' if value > 1 else 'lower'} {kind} risk{tirz}"


def discovery_assumption(verified: dict) -> str:
    """The 'effect sizes come from non-Middle-Eastern cohorts' statement, derived from the curated discovery ancestry."""
    with_mid = [v["rsid"] for v in verified["variants"] if "MID" in v.get("discovery_super_pops", [])]
    if with_mid:
        return ("Not every effect size here comes from a cohort without Middle Eastern participants: the discovery cohort for "
                + ", ".join(with_mid) + " included them. Check each source before reading these frequencies against its effect.")
    ancestries = sorted({a for v in verified["variants"] for a in v.get("discovery_super_pops", [])})
    return ("The effect sizes come from non-Middle-Eastern cohorts (discovery ancestry recorded in the curation: "
            + ", ".join(ancestries) + "). Where a source retested Middle Eastern participants that was a small replication, listed "
            "in the evidence-gap map; it did not produce the effect size. These frequencies therefore describe how common an "
            "allele is, not an effect measured in this population.")


# --- the analysis -------------------------------------------------------------------------------------------------------

def analyse(verified: dict, fx: dict, groups: list[str] | None = None) -> dict:
    groups = list(groups or GROUPS)
    rows = []
    for v in verified["variants"]:
        ref_counts = effect_counts(fx, v, REFERENCE)
        for pop in groups:
            c = ref_counts if pop == REFERENCE else effect_counts(fx, v, pop)
            r = {"rsid": v["rsid"], "gene": v["gene"], "outcome_kind": v["outcome_kind"], "direction": direction_text(v),
                 "effect_allele": v["effect_allele"], "population": pop, "population_label": POP_LABELS[pop],
                 "source": None, "ac": None, "an": None, "af": None, "af_lo": None, "af_hi": None,
                 "ratio": None, "ratio_lo": None, "ratio_hi": None, "ratio_note": "", "hwe": None,
                 "hom_observed": None, "hom_expected": None, "hwe_p": None, "het_observed": None}
            if c is None:
                r["ratio_note"] = "group_absent_from_gnomad_source"
            else:
                af = c["ac"] / c["an"]
                lo, hi = wilson(c["ac"], c["an"])
                r.update(source=c["source"], ac=c["ac"], an=c["an"], af=af, af_lo=lo, af_hi=hi, hwe=hwe(af),
                         hom_observed=c["hom_observed"], hom_expected=c["an"] / 2 * af * af)
                g = genotype_counts(c["ac_alt"], c["an"], c["hom_alt"])
                if g is not None:
                    r.update(het_observed=g["het"], hwe_p=hwe_exact(g["ref_hom"], g["het"], g["alt_hom"]))
                if pop == REFERENCE:
                    r["ratio_note"] = "reference"
                elif ref_counts is None:
                    r["ratio_note"] = "reference_population_absent"
                else:
                    q = frequency_ratio(ref_counts["ac"], ref_counts["an"], c["ac"], c["an"])
                    r.update(ratio=q["ratio"], ratio_lo=q["lo"], ratio_hi=q["hi"], ratio_note=q["note"])
            rows.append(r)
    assumptions = [ASSUMPTIONS_FIXED["hwe"], ASSUMPTIONS_FIXED["hwe_test"], ASSUMPTIONS_FIXED["not_response"], discovery_assumption(verified),
                   ASSUMPTIONS_FIXED["mid_label"], ASSUMPTIONS_FIXED["intervals"], ASSUMPTIONS_FIXED["source"]]
    return {"reference": REFERENCE, "groups": groups, "discovery_non_mid": not any("MID" in v.get("discovery_super_pops", []) for v in verified["variants"]), "dataset": fx["dataset"], "fetched": fx["fetched"],
            "reference_genome": fx["reference_genome"], "assumptions": assumptions, "rows": rows}


# --- outputs ------------------------------------------------------------------------------------------------------------

CSV_COLUMNS = ["rsid", "gene", "outcome_kind", "effect_allele_does", "effect_allele", "population", "population_label", "source",
               "effect_allele_count", "allele_number", "af", "af_ci_low", "af_ci_high", "ratio_mid_vs_population", "ratio_ci_low",
               "ratio_ci_high", "ratio_note", "hwe_non_carrier", "hwe_heterozygote", "hwe_homozygote", "hwe_carrier",
               "homozygotes_observed", "homozygotes_expected_hwe", "hwe_het_observed", "hwe_exact_p", "dataset", "fetched"]


def _f(x) -> str:
    return "" if x is None else f"{x:.6f}"


def write_csv(analysis: dict, path: Path) -> None:
    from clawbio.common.textio import write_text_lf_atomic
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_COLUMNS)
    for r in analysis["rows"]:
        h = r["hwe"] or {}
        w.writerow([r["rsid"], r["gene"], r["outcome_kind"], r["direction"], r["effect_allele"], r["population"], r["population_label"],
                    r["source"] or "", "" if r["ac"] is None else r["ac"], "" if r["an"] is None else r["an"], _f(r["af"]),
                    _f(r["af_lo"]), _f(r["af_hi"]), _f(r["ratio"]), _f(r["ratio_lo"]), _f(r["ratio_hi"]), r["ratio_note"],
                    _f(h.get("non_carrier")), _f(h.get("het")), _f(h.get("hom")), _f(h.get("carrier")),
                    "" if r["hom_observed"] is None else r["hom_observed"],
                    "" if r["hom_expected"] is None else f"{r['hom_expected']:.3f}",
                    "" if r["het_observed"] is None else r["het_observed"], "" if r["hwe_p"] is None else f"{r['hwe_p']:.6g}", analysis["dataset"], analysis["fetched"]])
    write_text_lf_atomic(Path(path), buf.getvalue())


def figure_footnote(analysis: dict) -> str:
    origin = ("Effect sizes come from non-Middle-Eastern discovery cohorts." if analysis["discovery_non_mid"]
              else "Some effect sizes come from cohorts that included Middle Eastern participants (see the assumptions).")
    return ("Ratio above 1 = effect allele more common in the Middle Eastern group. Allele frequency is not clinical response. "
            f"Hardy-Weinberg is assumed for genotype proportions (see the table).\n{origin} gnomAD v4, {analysis['fetched']}.")


def forest_figure(analysis: dict, path: Path) -> None:
    """One panel per variant: Middle Eastern / population frequency ratio with its 95% CI on a log axis. Deterministic bytes."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.ticker import NullFormatter, ScalarFormatter

    variants = list(dict.fromkeys(r["rsid"] for r in analysis["rows"]))
    ncols = 2
    nrows = math.ceil(len(variants) / ncols)
    fig = Figure(figsize=(11, 3.1 * nrows + 1.3))
    FigureCanvasAgg(fig)
    for i, rsid in enumerate(variants):
        ax = fig.add_subplot(nrows, ncols, i + 1)
        rows = [r for r in analysis["rows"] if r["rsid"] == rsid and r["population"] != analysis["reference"]]
        rows = list(reversed(rows))
        est = [r for r in rows if r["ratio"] is not None and r["ratio_lo"] is not None]
        for y, r in enumerate(rows):
            if r in est:
                ax.plot([r["ratio_lo"], r["ratio_hi"]], [y, y], color="#1f4e79", lw=1.6)
                ax.plot([r["ratio"]], [y], "s", color="#1f4e79", ms=5)
        ax.axvline(1.0, color="#999", lw=1, ls="--")
        ax.set_xscale("log")
        ax.set_ylim(-0.7, len(rows) - 0.3)
        if est:                                                 # each panel scales to its own data: one extreme ratio must not flatten the rest
            lo, hi = min(r["ratio_lo"] for r in est), max(r["ratio_hi"] for r in est)
            ax.set_xlim(min(lo, 1.0) / 1.4, max(hi, 1.0) * 1.4)
        else:
            ax.set_xlim(0.1, 10)
        left, right = ax.get_xlim()
        ax.set_xticks([t for t in (_TICKS_WIDE if right / left > 8 else _TICKS) if left <= t <= right])             # plain numbers; matplotlib's default log labels collide
        ax.xaxis.set_major_formatter(ScalarFormatter())
        ax.xaxis.set_minor_formatter(NullFormatter())
        missing = [r for r in rows if r not in est]
        if missing:
            ref = next((r for r in analysis["rows"] if r["rsid"] == rsid and r["population"] == analysis["reference"]), None)
            if ref and ref["af"] is not None and ref["ac"] == 0:
                why = f"0 of {ref['an']:,} Middle Eastern alleles carry\nthe effect allele: no ratio interval can be estimated"
            else:
                why = f"No ratio interval for {len(missing)} of {len(rows)} groups\n(zero allele count or group absent; see the table)"
            ax.text(0.5, 0.5 if not est else 0.04, why, transform=ax.transAxes, ha="center", va="center" if not est else "bottom",
                    fontsize=7, color="#7a3b00", bbox={"facecolor": "white", "edgecolor": "#c9a27a", "boxstyle": "round,pad=0.3"})
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([r["population_label"] for r in rows], fontsize=7)
        ax.tick_params(axis="x", labelsize=7)
        first = rows[0] if rows else {"gene": "", "direction": ""}
        ax.set_title(f"{rsid} ({first['gene'].split(' ')[0]}), effect allele {rows[0]['effect_allele'] if rows else ''}\n"
                     f"allele is associated with: {first['direction']}", fontsize=8)
        ax.set_xlabel("frequency ratio, Middle Eastern ÷ group (95% CI)", fontsize=7)
    fig.text(0.5, 0.01, figure_footnote(analysis), ha="center", fontsize=7, wrap=True)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(path), format="png", dpi=130, metadata={"Software": None})
