"""Run 3 from the supplied speech-level file. Requires Python 3.12 and NumPy."""
import csv
import math
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from statistics import NormalDist

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = f"src/{Path(__file__).name}"
BASE = "d35dbb922aa59397f4076df7c677db10902357ab"
HEADER = (
    "tool: Codex desktop; model: Codex (GPT-6 family, exact model ID and version "
    f"unavailable); date: 2026-12-04; script: {SCRIPT}"
)
SEED = 20595
PERMUTATIONS = 4999
BOOTSTRAPS = 2000
CRITICAL = NormalDist().inv_cdf(0.975)
AB_SET = "combined (part 2 rows 21-50 + round 2, 80)"
PERIODS = ("pre", "ramp", "late")
TYPES = ("spontaneous", "prepared")
SIDES = ("majority", "opposition", "unknown")
FIELDS = (
    "row", "dep", "period", "halfyear", "placebo_post_2019", "placebo_post_2020",
    "speech_type", "row27", "to_verify", "side", "n_tokens", "marker_count", "main_B",
)
INTEGER_FIELDS = {
    "row", "placebo_post_2019", "placebo_post_2020", "row27", "to_verify",
    "n_tokens", "marker_count", "main_B",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(relative_path):
    with (ROOT / relative_path).open(encoding="utf-8-sig", newline="") as stream:
        require(stream.readline().startswith("#"), "Expected the initial CSV comment.")
        reader = csv.DictReader(stream)
        return tuple(reader.fieldnames), list(reader)


def filter_rows(values, mask, reason, log):
    if isinstance(values, dict):
        before = len(values["row"])
        result = {key: value[mask] for key, value in values.items()}
        after = len(result["row"])
    else:
        before = len(values)
        result = [value for value in values if mask(value)]
        after = len(result)
    message = f"{reason}: {before} → {after} rows"
    log.append(message)
    print(message, flush=True)
    return result


def read_speeches():
    fields, records = read_csv("results/12_analysis_test_half.csv")
    require(fields == FIELDS, "Unexpected speech input columns.")
    data = {
        key: np.array([record[key] for record in records],
                      dtype=int if key in INTEGER_FIELDS else str)
        for key in fields
    }
    require(len(np.unique(data["row"])) == len(records), "Speech rows must be unique.")
    require(all(re.fullmatch(r"D[0-9]+", dep) for dep in data["dep"]),
            "Deputy identifiers must be pseudonymous.")
    require(np.all(data["n_tokens"] >= 150), "Invalid speech token count.")
    require(np.all((data["marker_count"] >= 0) & (data["marker_count"] <= data["n_tokens"])),
            "Invalid marker count.")
    for key in INTEGER_FIELDS - {"row", "n_tokens", "marker_count"}:
        require(np.isin(data[key], (0, 1)).all(), f"Unexpected flag value in {key}.")
    require(np.isin(data["side"], SIDES).all(), "Unexpected side.")
    require(np.isin(data["speech_type"], (*TYPES, "procedural", "other.unclear")).all(),
            "Unexpected speech type.")
    require(np.all((data["row27"] == 0) | (data["speech_type"] == "spontaneous")),
            "Row 2.7 must label spontaneous speeches.")
    require(np.all((data["to_verify"] == 0) | (data["speech_type"] == "prepared")),
            "To-verify mappings must label prepared speeches.")
    bins = {f"{year}H{half}" for year in range(2019, 2027) for half in (1, 2)}
    require(set(data["halfyear"]) == bins, "Unexpected half-year labels.")
    expected_period = np.where(data["halfyear"] <= "2022H2", "pre",
                               np.where(data["halfyear"] <= "2024H2", "ramp", "late"))
    require(np.array_equal(data["period"], expected_period), "Period and half-year disagree.")
    require(np.all(data["placebo_post_2020"] <= data["placebo_post_2019"]),
            "Placebo flag ordering disagrees.")
    for year in (2019, 2020):
        early = data["halfyear"] < f"{year}H2"
        late = data["halfyear"] > f"{year}H2"
        flag = data[f"placebo_post_{year}"]
        require(np.all(flag[early] == 0) and np.all(flag[late] == 1),
                "Placebo flags disagree with half-year outside launch bin.")
    for dep in np.unique(data["dep"]):
        group = data["dep"] == dep
        require(len(set(data["main_B"][group])) == 1, "Main B varies within a deputy.")
        require({"pre", "late"} <= set(data["period"][group]),
                "An option A deputy is missing a required period.")
    return data


def aggregate(index, values, n_groups):
    if values.ndim == 1:
        return np.bincount(index, weights=values, minlength=n_groups)
    return np.column_stack([aggregate(index, column, n_groups) for column in values.T])


def poisson_support(data):
    _, groups = np.unique(data["dep"], return_inverse=True)
    totals = aggregate(groups, data["marker_count"], groups.max() + 1)
    return totals[groups] > 0


def design(data, spec, *, label=None):
    if label is None:
        label = data["speech_type"] == "prepared"
    if spec.startswith("placebo_"):
        time = {"post": data[spec.replace("placebo_", "placebo_post_")] == 1}
    elif spec == "event":
        time = {bin_: data["halfyear"] == bin_
                for bin_ in sorted(set(data["halfyear"]) - {"2022H1"})}
    else:
        time = {period: data["period"] == period for period in ("ramp", "late")}
    columns = dict(time)
    if spec != "descriptive":
        columns["prepared"] = label
        columns.update({f"{name} × prepared": flag & label for name, flag in time.items()})
    side_levels = [side for side in SIDES if side in data["side"]]
    columns.update({f"side {side}": data["side"] == side for side in side_levels[1:]})
    return list(columns), np.array(list(columns.values()), dtype=float).T


@dataclass
class Fit:
    terms: list
    beta: np.ndarray
    covariance: np.ndarray | None

    def contrast(self, weights):
        vector = np.array([weights.get(term, 0) for term in self.terms])
        variance = float(vector @ self.covariance @ vector)
        require(variance >= 0, "Negative variance for contrast.")
        point = float(vector @ self.beta)
        margin = CRITICAL * math.sqrt(variance)
        return point, point - margin, point + margin


class FixedEffects:
    def __init__(self, data, terms, x):
        self.terms = terms
        self.x = x
        self.y = data["marker_count"].astype(float)
        self.tokens = data["n_tokens"].astype(float)
        self.deputies, self.group = np.unique(data["dep"], return_inverse=True)
        self.g = len(self.deputies)
        self.n = len(self.y)
        self.counts = self.sum_by_deputy(np.ones(self.n))
        self.marker_totals = self.sum_by_deputy(self.y)

    def sum_by_deputy(self, values):
        return aggregate(self.group, values, self.g)

    def poisson(self, multiplicity=None, start=None):
        """Profile out each deputy intercept using its observed marker total."""
        inference = multiplicity is None
        if inference:
            multiplicity = np.ones(self.g)
        weights = multiplicity[self.group]
        beta = np.zeros(self.x.shape[1]) if start is None else start.copy()
        log_tokens = np.log(self.tokens)

        def evaluate(candidate):
            eta = self.x @ candidate + log_tokens
            shift = float(eta.max())
            exposure = np.exp(eta - shift)
            totals = self.sum_by_deputy(exposure)
            mean = exposure * (self.marker_totals / totals)[self.group]
            likelihood = weights @ (self.y * (eta - (np.log(totals) + shift)[self.group]))
            return mean, likelihood

        for _ in range(100):
            mean, likelihood = evaluate(beta)
            deputy_mean = self.sum_by_deputy(mean[:, None] * self.x)
            centered = self.x - (deputy_mean / self.marker_totals[:, None])[self.group]
            hessian = centered.T @ ((weights * mean)[:, None] * centered)
            score = centered.T @ (weights * (self.y - mean))
            step = np.linalg.solve(hessian, score)
            if np.linalg.norm(step, ord=np.inf) < 1e-10:
                break
            for cut in range(25):
                candidate = beta + step / (2 ** cut)
                if evaluate(candidate)[1] >= likelihood - 1e-9:
                    beta = candidate
                    break
            else:
                raise ArithmeticError("Poisson Newton line search stalled.")
        else:
            raise ArithmeticError("Poisson Newton method did not converge.")
        covariance = self.clustered(hessian, centered, self.y - mean) if inference else None
        return Fit(self.terms, beta, covariance)

    def linear(self, multiplicity=None):
        inference = multiplicity is None
        if inference:
            multiplicity = np.ones(self.g)
        group = self.group
        rate = 1000 * self.y / self.tokens
        within_y = rate - (self.sum_by_deputy(rate) / self.counts)[group]
        within_x = self.x - (self.sum_by_deputy(self.x) / self.counts[:, None])[group]
        weighted_x = multiplicity[group, None] * within_x
        hessian = within_x.T @ weighted_x
        beta = np.linalg.solve(hessian, weighted_x.T @ within_y)
        residual = within_y - within_x @ beta
        covariance = self.clustered(hessian, within_x, residual) if inference else None
        return Fit(self.terms, beta, covariance)

    def clustered(self, hessian, centered, residual):
        scores = self.sum_by_deputy(centered * residual[:, None])
        influence = np.linalg.solve(hessian, scores.T)
        return self.g / (self.g - 1) * (influence @ influence.T)


def fit(data, spec, log, *, model="poisson", title=None):
    title = title or spec
    if model == "poisson":
        data = filter_rows(data, poisson_support(data),
                           f"{title}, deputies with positive marker totals", log)
    instance = FixedEffects(data, *design(data, spec))
    answer = getattr(instance, model)()
    return instance, answer, data


def direct_check(model, profile, family):
    """Check estimates and covariance with explicit dummy columns."""
    dummies = np.eye(model.g)[model.group]
    x = np.column_stack((model.x, dummies))
    k = len(model.terms)
    require(np.linalg.matrix_rank(x) == x.shape[1], "Direct check design has deficient rank.")
    if family == "poisson":
        offset = np.log(model.tokens)
        coefficients = np.r_[np.zeros(k),
                             np.log(model.marker_totals / model.sum_by_deputy(model.tokens))]
        for _ in range(100):
            mean = np.exp(x @ coefficients + offset)
            hessian = x.T @ (mean[:, None] * x)
            residual = model.y - mean
            step = np.linalg.solve(hessian, x.T @ residual)
            if np.linalg.norm(step, ord=np.inf) < 1e-10:
                break
            coefficients += step
        else:
            raise ArithmeticError("Direct dummy Poisson check did not converge.")
    else:
        rate = 1000 * model.y / model.tokens
        coefficients = np.linalg.lstsq(x, rate, rcond=None)[0]
        hessian = x.T @ x
        residual = rate - x @ coefficients
    cluster_scores = dummies.T @ (x * residual[:, None])
    influence = np.linalg.solve(hessian, cluster_scores.T)
    covariance = model.g / (model.g - 1) * (influence @ influence.T)
    np.testing.assert_allclose(profile.beta, coefficients[:k], rtol=1e-7, atol=1e-9)
    np.testing.assert_allclose(profile.covariance, covariance[:k, :k], rtol=1e-7, atol=1e-9)


def chi_square_tail(statistic, degrees):
    """Chi-square survival probability for positive integer degrees of freedom."""
    value = statistic / 2
    shape = 0.5 if degrees % 2 else 1.0
    tail = math.erfc(math.sqrt(value)) if degrees % 2 else math.exp(-value)
    while shape < degrees / 2:
        tail += value ** shape * math.exp(-value) / math.gamma(shape + 1)
        shape += 1
    return tail

@dataclass
class Entry:
    label: str
    point: str
    interval: str


@dataclass
class Report:
    filename: str
    title: str
    entries: list
    notes: list

    def add(self, label, values, units="%", *, transform=None):
        def format_number(value):
            if transform is not None:
                value = transform(value)
            return f"{value:+.4f}{units}"

        point, lower, upper = values
        interval = (f"[{format_number(lower)}, {format_number(upper)}]"
                    if lower is not None else "Unbounded")
        self.entries.append(Entry(label, format_number(point), interval))

    def statistic(self, label, value):
        self.entries.append(Entry(label, str(value), "—"))

    def sample(self, label, data):
        self.statistic(f"{label} speeches", len(data["row"]))
        self.statistic(f"{label} deputies", len(np.unique(data["dep"])))

    def render(self):
        rows = [f"| {entry.label} | {entry.point} | {entry.interval} |"
                for entry in self.entries]
        return "\n".join([
            HEADER, "", f"# {self.title}", "",
            "| Quantity | Estimate or count | 95% CI |", "| --- | ---: | --- |", *rows,
            "", *self.notes, "",
        ])


def report(number, slug, title):
    return Report(f"results/40_run3_{number}_{slug}.md", title, [], [])


def proportional(beta):
    return 100 * math.expm1(beta)


def poisson_terms(output, answer, title, *terms):
    for term in terms:
        output.add(f"{title} · {term}", answer.contrast({term: 1}), transform=proportional)


def halfyear_index(label):
    return int(label[:4]) + (int(label[-1]) - 1) / 2


def event_study(main, log):
    output = report("03", "event_study", "Event study and pre-trend")
    _, answer, data = fit(main, "event", log)
    output.sample("Event study", data)
    bins = sorted(set(data["halfyear"]) - {"2022H1"})
    for bin_ in bins:
        poisson_terms(output, answer, "Event study", bin_, f"{bin_} × prepared")

    pre_bins = sorted(set(data["halfyear"][data["period"] == "pre"]))
    late_bins = sorted(set(data["halfyear"][data["period"] == "late"]))
    pre_terms = [f"{bin_} × prepared" for bin_ in pre_bins if bin_ != "2022H1"]
    indices = [answer.terms.index(term) for term in pre_terms]
    pre_beta = answer.beta[indices]
    pre_covariance = answer.covariance[np.ix_(indices, indices)]
    wald = pre_beta @ np.linalg.solve(pre_covariance, pre_beta)
    output.statistic("Joint pre-interaction Wald χ²", f"{wald:.6f}")
    output.statistic("Joint pre-interaction degrees of freedom", len(indices))
    output.statistic("Joint pre-interaction p-value", f"{chi_square_tail(wald, len(indices)):.6f}")

    pre_times = np.array([halfyear_index(bin_) for bin_ in pre_bins])
    center = pre_times.mean()
    history = np.column_stack((np.ones(len(pre_bins)), pre_times - center))
    trend = np.linalg.pinv(history)
    late_center = np.mean([halfyear_index(bin_) for bin_ in late_bins])
    projection = np.array([1, late_center - center]) @ trend
    late_weights = {f"{bin_} × prepared": 1 / len(late_bins) for bin_ in late_bins}
    projection_weights = {f"{bin_} × prepared": value
                          for bin_, value in zip(pre_bins, projection)}
    contrast_weights = dict(late_weights)
    contrast_weights.update({term: -value for term, value in projection_weights.items()})
    vector_slope = {f"{bin_} × prepared": value for bin_, value in zip(pre_bins, trend[1])}
    output.add("Pre-trend slope in the log gap per year", answer.contrast(vector_slope), "")
    output.add("Projected late log gap", answer.contrast(projection_weights), "")
    output.add("Mean observed late log gap", answer.contrast(late_weights), "")
    output.add("Observed minus projected late log gap", answer.contrast(contrast_weights), "")
    output.notes.append(
        "Reference: 2022H1. Time coefficients describe spontaneous speeches; interaction "
        "coefficients are changes in the prepared-versus-spontaneous gap relative to the reference. "
        "The pre-trend includes the normalized reference gap of zero. Late bins receive equal "
        "weight, including the partial final bin. Contrast intervals use the full event-study covariance."
    )
    return output


def placebo_study(main, main_answer, main_data, log):
    output = report("04", "placebos", "Placebo dates and within-deputy permutation")
    pre = filter_rows(main, main["period"] == "pre", "Placebo date models, keep pre only", log)
    for year in (2019, 2020):
        name = f"30 November {year}"
        _, answer, data = fit(pre, f"placebo_{year}", log, title=f"Placebo {year}")
        output.sample(name, data)
        poisson_terms(output, answer, name, "post", "post × prepared")

    terms, x = design(main_data, "main")
    index = terms.index("late × prepared")
    model = FixedEffects(main_data, terms, x)
    original = main_data["speech_type"] == "prepared"
    deputy_rows = [np.flatnonzero(model.group == group) for group in range(model.g)]
    rng = np.random.default_rng(SEED)
    magnitude = abs(main_answer.beta[index])
    exceedances = 0
    for _ in range(PERMUTATIONS):
        shuffled = original.copy()
        for rows in deputy_rows:
            shuffled[rows] = rng.permutation(original[rows])
        _, model.x = design(main_data, "main", label=shuffled)
        beta = model.poisson(np.ones(model.g), start=main_answer.beta).beta[index]
        exceedances += abs(beta) >= magnitude - 1e-12
    poisson_terms(output, main_answer, "Observed interaction used in permutation", "late × prepared")
    output.statistic("Valid within-deputy permutations", PERMUTATIONS)
    output.statistic("At least as extreme as observed", exceedances)
    output.statistic("Two-sided permutation p-value", f"{(1 + exceedances) / (1 + PERMUTATIONS):.6f}")
    output.notes.append(
        "The placebo models use the supplied date flags with a post indicator, prepared, "
        "and their interaction. The permutation uses the full sample B model including ramp. "
        "It compares absolute log-coefficients and preserves each deputy's number of prepared speeches. "
        "This check assumes exchangeability of prepared labels within deputy under the permutation null."
    )
    return output


def load_hand_labels(log):
    _, published = read_csv("results/07_ab.csv")
    _, strata = read_csv("results/07_ab_strata.csv")
    selected = {}
    for version in ("v1", "v0.2"):
        for scope in ("all three", "without row 2.7"):
            def matches(row):
                return (row["set"] == AB_SET and row["label_version"] == version
                        and row["spontaneous_strata"] == scope)

            point = filter_rows(published, matches, f"Published a and b, {version}, {scope}", log)
            subset = filter_rows(strata, matches, f"Hand-label strata, {version}, {scope}", log)
            require(len(point) == 1, "Expected one published hand-label record.")
            names = {"prepared", "row_2.6", "other_spontaneous"}
            if scope == "all three":
                names.add("row_2.7")
            require({row["stratum"] for row in subset} == names and len(subset) == len(names),
                    "Unexpected hand-label strata.")
            labelled = {row["stratum"]: (int(row["N_used"]), int(row["n_labelled"]),
                                        int(row["n_manuel_prepared"])) for row in subset}
            total = sum(pop for name, (pop, _, _) in labelled.items() if name != "prepared")
            rates = {name: successes / n for name, (_, n, successes) in labelled.items()}
            a = rates["prepared"]
            b = sum(pop / total * rates[name] for name, (pop, _, _) in labelled.items()
                    if name != "prepared")
            for key, value in (("a", a), ("b", b), ("a_minus_b", a - b)):
                require(abs(float(point[0][key]) - value) <= 0.00005001,
                        "Strata calculation does not reproduce the published rounded a and b.")
            selected[version, scope] = (a, b, labelled)
    return selected


def bootstrap_fits(model, answer, family, draws, index):
    fitted = []
    for multiplicity in draws:
        if family == "poisson":
            trial = model.poisson(multiplicity, start=answer.beta)
            fitted.append(proportional(trial.beta[index]))
        else:
            trial = model.linear(multiplicity)
            fitted.append(trial.beta[index])
    return np.array(fitted)


def correct_misclassification(correction_models, log):
    output = report("07", "correction", "Correction for speech-type misclassification")
    all_labels = load_hand_labels(log)
    cluster_seed, label_seed = np.random.SeedSequence(SEED).spawn(2)
    cluster_rng = np.random.default_rng(cluster_seed)
    label_rng = np.random.default_rng(label_seed)

    for scope, (poisson, linear) in correction_models.items():
        p_model, p_result = poisson
        l_model, l_result = linear
        require(np.array_equal(p_model.deputies, l_model.deputies),
                "Paired bootstrap needs the same deputies for both families.")
        index = p_result.terms.index("late × prepared")
        draws = cluster_rng.multinomial(p_model.g, np.full(p_model.g, 1 / p_model.g),
                                        size=BOOTSTRAPS)
        estimates = {
            "Poisson": (proportional(p_result.beta[index]),
                        bootstrap_fits(p_model, p_result, "poisson", draws, index), "%"),
            "Additive": (l_result.beta[index],
                         bootstrap_fits(l_model, l_result, "linear", draws, index), ""),
        }
        for version in ("v1", "v0.2"):
            a, b, strata = all_labels[version, scope]
            stratum_draws = {
                name: label_rng.binomial(n, successes / n, size=BOOTSTRAPS) / n
                for name, (_, n, successes) in strata.items()
            }
            spontaneous = [name for name in strata if name != "prepared"]
            population = sum(strata[name][0] for name in spontaneous)
            draw_a = stratum_draws["prepared"]
            draw_b = sum(strata[name][0] * stratum_draws[name] / population
                         for name in spontaneous)
            gaps = draw_a - draw_b
            positive = gaps > 0
            nonpositive = BOOTSTRAPS - np.count_nonzero(positive)
            title = f"{version}, {scope}"
            for name, estimate, values in (("a", a, draw_a), ("b", b, draw_b),
                                           ("a − b", a - b, gaps)):
                interval = np.quantile(values, [0.025, 0.975])
                output.add(f"{title} · {name}", (estimate, *interval), "")
            output.statistic(f"{title} · draws with a − b ≤ 0", nonpositive)
            output.statistic(f"{title} · share of draws with a − b ≤ 0",
                             f"{100 * nonpositive / BOOTSTRAPS:.4f}%")
            for family, (estimate, values, units) in estimates.items():
                valid = filter_rows(
                    list(zip(values, gaps)), lambda pair: pair[1] > 0,
                    f"{title}, {family}, positive a − b for ratio", log,
                )
                if nonpositive / BOOTSTRAPS > 0.025:
                    interval = (None, None)
                else:
                    interval = np.quantile([value / gap for value, gap in valid], [0.025, 0.975])
                output.add(f"{title} · {family} corrected interaction",
                           (estimate / (a - b), *interval), units)
    output.statistic("Bootstrap draws per model and calibration", BOOTSTRAPS)
    output.notes.append(
        "Additive results are in markers per 1,000 tokens. The Poisson correction divides the "
        "proportional change by a − b and is approximate. Calibration uses the combined hand labels "
        "with the prepared count and population-weighted spontaneous strata. The reconstructed "
        "unrounded a and b reproduce the published rounded inputs. The v1 other-spontaneous "
        "stratum has one hand label, so that stratum contributes no empirical bootstrap variance. "
        "Each bootstrap resamples deputy clusters with replacement and independently resamples "
        "binary hand labels within each stratum. The correction assumes classification errors are "
        "unrelated to marker use and any LLM-associated effect is confined to truly prepared speeches. "
        "The Poisson approximation also assumes a small effect and similar baseline marker rates."
    )
    return output

CHOICES = (
    "Used Python and NumPy. Profiled out deputy intercepts in Poisson by conditioning on each "
    "deputy's marker total and used within-deputy demeaning for unweighted additive least squares.",
    "Used the G/(G−1) cluster sandwich correction chosen by Manuel for the MDE report, with "
    "normal 95% critical values and intervals transformed from the log scale for Poisson.",
    "Used majority and spontaneous as pooled reference categories and pre as the period reference. "
    "Single-period or single-type deputies were retained. All-zero deputy–subsample totals in "
    "Poisson were handled as fixed effects tending to negative infinity and logged by fit.",
    "Used both unweighted half-year OLS for the pre-trend and an asymptotic joint Wald test. "
    "Included the fixed zero reference in the trend, used equally spaced half-years, "
    "and averaged the late bins equally including the partial final bin. Projected to the "
    "mean late-bin time and used the joint event-study covariance for the observed-minus-projected contrast.",
    "Used a single post dummy, a prepared dummy and their interaction at each fake launch. "
    "Used 4,999 within-deputy shuffles over the full sample B model including ramp, an absolute "
    "log-coefficient statistic, a 1e-12 tolerance for floating-point ties, and the plus-one p-value.",
    "Estimated separate fixed-effects regressions by side for the robustness check. "
    "The side indicator is constant within each such regression. These fits are side-specific estimates.",
    "Used an unweighted linear regression on markers per 1,000 tokens, with the same model "
    "terms, and also fit its row 2.7 exclusion for the correction. The archived prediction "
    "file was outside the permitted inputs, so the additive estimates are reported for later comparison.",
    "Reconstructed unrounded a and b from the stratum counts after checking agreement with the "
    "rounded published table. Used exact binomial equivalents of resampling binary hand labels "
    "with replacement in each stratum. Used v0.2 as a calibration sensitivity on the same "
    "analysis speeches, without changing their v1 speech labels.",
    "Used NumPy PCG64 with seed 20595. For the bootstrap, split a seed sequence into independent "
    "deputy and label streams. Paired the deputy draws across additive and Poisson fits and "
    "across calibration versions within a sample. Used separate hand-label draws per calibration.",
    "For a bounded corrected interval, used linearly interpolated percentiles of draws with "
    "positive a − b and reported the count of excluded draws. Intervals for a, b and a − b "
    "use all calibration draws. Sample counts and hypothesis-test diagnostics are descriptive "
    "numbers and have no corresponding confidence interval.",
    "Compared the observed headline confidence interval with both zero and the 8% substantive "
    "threshold. Reported separate subgroup intervals without inferring a subgroup difference "
    "from their significance. Other intervals are pointwise.",
)


def power_context(descriptive):
    sources = (
        ("A", "results/11_mde_derivation.md", r"^\| G/\(G-1\) \(main, Manuel's choice\) \|.*\| ([\d.]+)% \| 8% \|$"),
        ("B", "results/12b_main_sample_options.md", r"^\| B \| 1399 \| 61 \| [\d.]+ \| ([\d.]+)% \|$"),
    )
    for option, path, pattern in sources:
        with (ROOT / path).open(encoding="utf-8-sig") as stream:
            for line in stream:
                match = re.fullmatch(pattern, line.rstrip("\r\n"))
                if match:
                    descriptive.statistic(f"Derivation-half MDE · option {option}", match[1] + "%")
                    break
            else:
                raise ValueError(f"Power line for option {option} was not found.")
    descriptive.notes.append(
        "The derivation-half MDEs come from src/19_mde_derivation.py and "
        "src/21b_main_sample_options.py, via their permitted power reports. The MDEs are power "
        "calculations, with no test-half estimate or interval."
    )


def summarize(reports, log, conclusion):
    all_rows = [
        f"| {entry.label} | {entry.point} | {entry.interval} | "
        f"{output.filename} | {SCRIPT} |"
        for output in reports for entry in output.entries
    ]
    text = [
        HEADER, "", "# Run 3 summary", "",
        f"Analysis inputs were pinned to project commit {BASE}. "
        "The run used the supplied test-half speech table and the permitted calibration and "
        "power inputs. Estimates concern the rate of the frozen vocabulary.",
        "", conclusion, "",
        "| Quantity | Estimate or count | 95% CI | Results file | Script |",
        "| --- | ---: | --- | --- | --- |", *all_rows, "",
        "## Choices the plan leaves open", "", *(f"- {choice}" for choice in CHOICES),
        "", "## Row counts after filters", "", *(f"- {message}" for message in log),
        "", "## What I learned", "",
        "The two ways of fitting deputy fixed effects agreed numerically in independent matrix "
        "calculations for the headline Poisson and additive regressions. The hand-label strata "
        "reproduced the rounded calibration input. The supplied table supports the analysis "
        "without individual identifiers beyond its own deputy index. It does not contain sitting "
        "dates or legislatures, so XVIII eligibility and exact launch-day assignment depend on the "
        "supplied flags. These estimates concern marker vocabulary and support no causal claim.",
        "",
    ]
    return "\n".join(text)


def run():
    log = []
    option_a_all = read_speeches()
    main_all = filter_rows(option_a_all, option_a_all["main_B"] == 1, "Option B flag", log)
    main = filter_rows(main_all, np.isin(main_all["speech_type"], TYPES),
                       "Option B, prepared and spontaneous", log)
    descriptive = report("01", "descriptive", "Sample and descriptive marker-rate estimates")
    descriptive.sample("Option A all types", option_a_all)
    descriptive.sample("Option B all types", main_all)
    descriptive.sample("Option B prepared and spontaneous", main)
    for bin_ in sorted(set(main["halfyear"])):
        in_bin = main["halfyear"] == bin_
        descriptive.statistic(f"{bin_} · Option B speeches", np.count_nonzero(in_bin))
        descriptive.statistic(f"{bin_} · Option B deputies", len(np.unique(main["dep"][in_bin])))
    for period in PERIODS:
        for speech_type in reversed(TYPES):
            cell = (main["period"] == period) & (main["speech_type"] == speech_type)
            descriptive.statistic(f"{period} {speech_type} speeches", np.count_nonzero(cell))
            descriptive.statistic(f"{period} {speech_type} deputies", len(np.unique(main["dep"][cell])))
    identify = [
        len(set(zip(main["period"][main["dep"] == dep], main["speech_type"][main["dep"] == dep]))
            & {(period, kind) for period in ("pre", "late") for kind in TYPES}) == 4
        for dep in np.unique(main["dep"])
    ]
    descriptive.statistic("Option B deputies observed with both types in pre and late", sum(identify))
    _, result, data = fit(main, "descriptive", log)
    descriptive.sample("Descriptive model", data)
    poisson_terms(descriptive, result, "Versus pre", "ramp", "late")
    power_context(descriptive)

    main_output = report("02", "main_test", "Prepared × late main test and sensitivities")
    main_model, main_answer, main_data = fit(main, "main", log, title="Headline Option B")
    direct_check(main_model, main_answer, "poisson")
    print("Explicit-dummy check of headline Poisson coefficients and covariance agreed.", flush=True)
    main_output.sample("Headline Option B", main_data)
    poisson_terms(main_output, main_answer, "Headline Option B", "late × prepared", "ramp × prepared")
    no27 = filter_rows(main, main["row27"] == 0, "Option B, exclude row 2.7", log)
    p_no27, a_no27, no27_data = fit(no27, "main", log, title="Option B without row 2.7")
    main_output.sample("Option B without row 2.7", no27_data)
    poisson_terms(main_output, a_no27, "Option B without row 2.7", "late × prepared")
    option_a = filter_rows(option_a_all, np.isin(option_a_all["speech_type"], TYPES),
                           "Option A, prepared and spontaneous", log)
    _, option_a_answer, a_data = fit(option_a, "main", log, title="Option A sensitivity")
    main_output.sample("Option A sensitivity", a_data)
    poisson_terms(main_output, option_a_answer, "Option A sensitivity", "late × prepared")
    point, lower, upper = map(proportional, main_answer.contrast({"late × prepared": 1}))
    zero = "includes zero" if lower <= 0 <= upper else "excludes zero"
    threshold = ("lies below 8%" if upper < 8 else
                 "lies at or above 8%" if lower >= 8 else "includes the 8% threshold")
    conclusion = (
        f"Headline Option B: {point:+.4f}% (95% CI [{lower:+.4f}%, {upper:+.4f}%]). "
        f"The interval {zero} and {threshold}. "
        + ("The interval supports the falsifier of no positive differential rise." if upper <= 0 else
         "The interval excludes the falsifier of no positive differential rise." if lower > 0 else
         "The interval leaves the falsifier of no positive differential rise unresolved.")
    )
    main_output.notes.extend([conclusion, "", "The explicit-dummy Poisson check reproduced "
                             "the profiled coefficients and cluster covariance."])

    event = event_study(main, log)
    placebo = placebo_study(main, main_answer, main_data, log)

    robustness = report("05", "robustness", "Government side and to-verify robustness")
    known = filter_rows(main, np.isin(main["side"], SIDES[:2]),
                        "Side robustness only, exclude unknown side", log)
    robustness.statistic("Unknown-side speeches excluded for side robustness",
                         len(main["row"]) - len(known["row"]))
    for side in SIDES[:2]:
        selected = filter_rows(known, known["side"] == side, f"Keep {side} speeches", log)
        _, answer, data = fit(selected, "main", log, title=f"Side robustness, {side}")
        robustness.sample(side.capitalize(), data)
        poisson_terms(robustness, answer, side.capitalize(), "late × prepared")
    verified = filter_rows(main, main["to_verify"] == 0, "Exclude to-verify mappings", log)
    _, answer, data = fit(verified, "main", log, title="Without to-verify speeches")
    robustness.sample("Without to-verify speeches", data)
    poisson_terms(robustness, answer, "Without to-verify speeches", "late × prepared")
    robustness.notes.append("The two side regressions estimate separate interactions by speech "
                            "side. Unknown side was retained as a category in the other fits.")

    additive = report("06", "additive", "Additive linear comparison")
    _, answer, data = fit(main, "descriptive", log, model="linear")
    additive.sample("Additive Option B", data)
    for term in ("late", "ramp"):
        additive.add(f"Descriptive additive · {term} vs pre", answer.contrast({term: 1}), "")
    l_model, l_result, _ = fit(main, "main", log, model="linear")
    direct_check(l_model, l_result, "linear")
    print("Explicit-dummy check of additive coefficients and covariance agreed.", flush=True)
    l_no27, la_no27, _ = fit(no27, "main", log, model="linear")
    additive.sample("Additive Option B without row 2.7", no27)
    for title, answer, terms in (
        ("Additive Option B", l_result, ("late × prepared", "ramp × prepared")),
        ("Additive Option B without row 2.7", la_no27, ("late × prepared",)),
    ):
        for term in terms:
            additive.add(f"{title} · {term}", answer.contrast({term: 1}), "")
    additive.notes.append("Units: markers per 1,000 tokens. The explicit-dummy additive check "
                          "reproduced coefficients and cluster covariance from demeaning. "
                          "The archived prediction was outside the permitted inputs.")

    correction = correct_misclassification({
        "all three": ((main_model, main_answer), (l_model, l_result)),
        "without row 2.7": ((p_no27, a_no27), (l_no27, la_no27)),
    }, log)

    reports = [descriptive, main_output, event, placebo, robustness, additive, correction]
    rendered = {output.filename: output.render() for output in reports}
    rendered["results/49_run3_summary.md"] = summarize(reports, log, conclusion)
    print(conclusion, flush=True)
    return rendered


if __name__ == "__main__":
    from hashlib import sha256

    require(sys.argv[1:] in ([], ["--write"]), "Use --write to create the reports.")
    sys.stdout.reconfigure(encoding="utf-8")
    rendered = run()
    if sys.argv[1:]:
        require(not any((ROOT / path).exists() for path in rendered),
                "A run 3 result already exists. The script creates files exclusively.")
    for path, content in rendered.items():
        payload = content.encode("utf-8")
        if sys.argv[1:]:
            with (ROOT / path).open("xb") as stream:
                stream.write(payload)
        print(f"{sha256(payload).hexdigest()}  {path}", flush=True)
