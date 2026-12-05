library(fixest)

# Run from the repository root, or supply the CSV path as the first argument.
args <- commandArgs(trailingOnly = TRUE)
csv_path <- if (length(args) > 0) args[1] else "results/12_analysis_test_half.csv"
d <- read.csv(csv_path, skip = 1, stringsAsFactors = FALSE)

print(names(d))
print(table(d$period, useNA = "ifany"))
print(table(d$speech_type, useNA = "ifany"))
print(table(d$side, useNA = "ifany"))

rows_before <- nrow(d)
d <- subset(d, main_B == 1 & speech_type %in% c("prepared", "spontaneous"))
n_deputies <- length(unique(d$dep))
cat(sprintf(
  "Main sample B, prepared or spontaneous: %d -> %d speeches, %d deputies\n",
  rows_before, nrow(d), n_deputies
))
if (nrow(d) != 1687L || n_deputies != 57L) {
  stop("Expected 1687 speeches and 57 deputies after filtering.")
}

if (!all(d$period %in% c("pre", "ramp", "late"))) {
  stop("Unexpected period labels in the model sample.")
}
if (anyNA(d$dep) || any(!nzchar(d$dep))) {
  stop("Missing deputy identifier in the model sample.")
}
if (any(!is.finite(d$n_tokens) | d$n_tokens <= 0)) {
  stop("Token counts must be finite and positive.")
}

d$late <- as.numeric(d$period == "late")
d$ramp <- as.numeric(d$period == "ramp")
d$prepared <- as.numeric(d$speech_type == "prepared")
d$side[!is.na(d$side) & d$side == ""] <- "unknown"
d$side <- relevel(factor(d$side), ref = "majority")

model <- fepois(
  marker_count ~ late + ramp + prepared + late:prepared + ramp:prepared + side | dep,
  data = d,
  offset = ~log(n_tokens),
  cluster = ~dep
)
model_summary <- summary(model)
print(model_summary)
cat(sprintf(
  "Model estimation: %d -> %d speeches after fixest exclusions\n",
  nrow(d), nobs(model)
))
if (nobs(model) != nrow(d)) {
  stop("The model excluded speeches. Review the fixest notes before comparing with run 1.")
}

term <- "late:prepared"
b <- model_summary$coeftable[term, "Estimate"]
se <- model_summary$coeftable[term, "Std. Error"]
ci_wald <- 100 * expm1(b + c(-1, 1) * 1.96 * se)
ci_fixest_log <- confint(model, parm = term, level = 0.95)[term, ]
ci_fixest <- 100 * expm1(ci_fixest_log)

cat(sprintf("R %s, fixest %s\n", getRversion(), packageVersion("fixest")))
cat(sprintf("%s: b = %.8f, clustered SE = %.8f\n", term, b, se))
cat(sprintf("Proportional change: %+.4f%%\n", 100 * expm1(b)))
cat(sprintf("95%% Wald CI (1.96): [%+.4f%%, %+.4f%%]\n", ci_wald[1], ci_wald[2]))
cat(sprintf("95%% fixest CI (log): [%.8f, %.8f]\n", ci_fixest_log[1], ci_fixest_log[2]))
cat(sprintf("95%% fixest CI: [%+.4f%%, %+.4f%%]\n", ci_fixest[1], ci_fixest[2]))