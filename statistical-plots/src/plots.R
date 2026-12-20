# Simulates data, runs every card's ggplot2 code, and writes
#   build/cards.json   the text of each card
#   build/thumbs/      a PNG of each card's plot
# Run from the statistical-plots/ directory:  Rscript src/plots.R
suppressPackageStartupMessages({
  library(ggplot2); library(survival)
})
set.seed(42)
pal <- c("#1b6ca8", "#e0782f", "#3a9a5b", "#8e5ba8", "#c23b3b")
options(ggplot2.discrete.colour = pal, ggplot2.discrete.fill = pal)
theme_set(theme_minimal(base_size = 10))

# ---------------- shared simulated data ----------------
n <- 3000; prev <- 0.05
yy <- rbinom(n, 1, prev)
score_a <- rnorm(n, ifelse(yy == 1, 1.9, 0))
score_b <- rnorm(n, ifelse(yy == 1, 1.0, 0))
curves <- function(s, y) {
  o <- order(s, decreasing = TRUE); y <- y[o]
  tp <- cumsum(y); fp <- cumsum(1 - y)
  data.frame(score = s[o], tpr = tp / sum(y), fpr = fp / sum(1 - y),
             precision = tp / (tp + fp), recall = tp / sum(y))
}
ca <- curves(score_a, yy); cb <- curves(score_b, yy)
prob <- fitted(glm(yy ~ score_a, family = binomial))

SH <- new.env()
SH$roc <- rbind(data.frame(fpr = c(0, ca$fpr), tpr = c(0, ca$tpr), model = "A"),
                data.frame(fpr = c(0, cb$fpr), tpr = c(0, cb$tpr), model = "B"))
SH$pr <- rbind(data.frame(recall = ca$recall, precision = ca$precision, model = "A"),
               data.frame(recall = cb$recall, precision = cb$precision, model = "B"))
SH$prev <- prev
g <- function(x) (x - prev) / ((1 - prev) * x)
SH$prg <- subset(data.frame(recall_gain = g(cb$recall), precision_gain = g(cb$precision)),
                 recall_gain >= 0 & precision_gain >= 0)
SH$det <- subset(data.frame(fpr = ca$fpr, fnr = 1 - ca$tpr), fpr > 0 & fpr < 1 & fnr > 0 & fnr < 1)
se <- 0.9; sp <- 0.95; p <- 10^seq(-3, log10(0.5), length.out = 200)
SH$pv <- rbind(data.frame(prevalence = p, metric = "PPV", value = se * p / (se * p + (1 - sp) * (1 - p))),
               data.frame(prevalence = p, metric = "NPV", value = sp * (1 - p) / (sp * (1 - p) + (1 - se) * p)))
th <- seq(0.02, 0.9, length.out = 120)
thr <- do.call(rbind, lapply(th, function(t) {
  tp <- sum(prob >= t & yy == 1); fp <- sum(prob >= t & yy == 0); fn <- sum(prob < t & yy == 1)
  pr <- ifelse(tp + fp == 0, NA, tp / (tp + fp)); rc <- tp / (tp + fn)
  data.frame(threshold = t, metric = c("precision", "recall", "F1"),
             value = c(pr, rc, 2 * pr * rc / (pr + rc)))
}))
SH$thr <- thr
truth <- sample(c("A", "B", "C"), 600, TRUE, prob = c(.5, .3, .2))
predicted <- ifelse(runif(600) < .78, truth, sample(c("A", "B", "C"), 600, TRUE))
SH$cm <- dplyr::count(data.frame(truth, predicted), truth, predicted)
SH$df <- data.frame(prob = prob, y = yy, score = score_a,
                    class = factor(yy, labels = c("negative", "positive")))
o <- order(prob, decreasing = TRUE)
gain <- data.frame(frac_screened = seq_len(n) / n, frac_captured = cumsum(yy[o]) / sum(yy))
gain$lift <- gain$frac_captured / gain$frac_screened
SH$gain <- gain[seq(10, n, by = 10), ]
pt <- seq(0.01, 0.5, length.out = 100)
nb <- sapply(pt, function(t) sum(prob >= t & yy == 1) / n - sum(prob >= t & yy == 0) / n * t / (1 - t))
SH$dca <- rbind(data.frame(threshold = pt, net_benefit = nb, strategy = "model"),
                data.frame(threshold = pt, net_benefit = prev - (1 - prev) * pt / (1 - pt), strategy = "treat all"),
                data.frame(threshold = pt, net_benefit = 0, strategy = "treat none"))
SH$roc_pts <- ca[round(seq(1, n, length.out = 25)), c("fpr", "tpr")]
nn <- seq(100, 3000, by = 100)
SH$lc <- rbind(data.frame(n = nn, set = "train", score = 0.99 - 0.07 * (1 - exp(-nn / 600))),
               data.frame(n = nn, set = "validation", score = 0.90 - 0.25 * exp(-nn / 500)))
SH$lc$lo <- SH$lc$score - 0.03 * exp(-SH$lc$n / 1500); SH$lc$hi <- SH$lc$score + 0.03 * exp(-SH$lc$n / 1500)
pp <- 10^seq(-3, 2, length.out = 30)
SH$vc <- rbind(data.frame(param = pp, set = "train", score = 0.7 + 0.29 * plogis(1.5 * log10(pp))),
               data.frame(param = pp, set = "validation", score = 0.7 + 0.18 * exp(-(log10(pp) - 0)^2 / 1.5)))
feats <- c("age", "BMI", "LDL", "SBP", "HbA1c", "smoker"); beta <- c(1.2, 0.9, 0.7, 0.5, 0.3, 0.15)
SH$shap <- do.call(rbind, lapply(seq_along(feats), function(i) {
  v <- runif(300); data.frame(feature = feats[i], value = v, shap = beta[i] * (v - .5) * 2 + rnorm(300, 0, .08))
}))
xg <- seq(0, 10, length.out = 50)
SH$ice <- do.call(rbind, lapply(1:60, function(i) {
  a <- rnorm(1, 0, .6); b <- rnorm(1, 1, .4)
  data.frame(id = i, x = xg, yhat = a + b * sin(xg / 2) + 0.1 * xg)
}))
G <- 6000
bm <- exp(rnorm(G, 5, 1.6)); lfc <- rnorm(G, 0, 0.25)
de_idx <- sample(G, 350); lfc[de_idx] <- rnorm(350, sample(c(-2.2, 2.2), 350, TRUE), 0.8)
lfc[-de_idx] <- 0
lse <- 0.1 + 1.5 / sqrt(bm)
obs <- lfc + rnorm(G, 0, lse)
pv_ <- 2 * pnorm(-abs(obs / lse))
de <- data.frame(base_mean = bm, log2fc = obs, pvalue = pv_, padj = p.adjust(pv_, "BH"))
de$sig <- ifelse(de$padj < 0.05 & abs(de$log2fc) > 1, ifelse(de$log2fc > 0, "up", "down"), "ns")
SH$de <- de
chr_len <- round(seq(250, 60, length.out = 22)) * 1e6
gw <- do.call(rbind, lapply(1:22, function(k) data.frame(chr = k, pos = sort(runif(700, 0, chr_len[k])))))
gw$p <- runif(nrow(gw))
for (pk in list(c(6, 3.2e7), c(11, 6e7), c(17, 2e7))) {
  i <- gw$chr == pk[1]; d <- abs(gw$pos[i] - pk[2])
  gw$p[i] <- pmin(gw$p[i], 10^-(10 * exp(-d / 1e6)) * runif(sum(i)))
}
gw$pos_cum <- gw$pos + c(0, cumsum(chr_len))[gw$chr]
SH$gwas <- gw
m <- matrix(rnorm(30 * 12), 30, 12, dimnames = list(paste0("g", 1:30), paste0("s", 1:12)))
m[1:12, 1:6] <- m[1:12, 1:6] + 2.5; m[13:22, 7:12] <- m[13:22, 7:12] + 2.5
z <- t(scale(t(m)))
ro <- rownames(z)[hclust(dist(z))$order]; co <- colnames(z)[hclust(dist(t(z)))$order]
SH$long <- data.frame(gene = factor(rep(rownames(z), 12), levels = ro),
                      sample = factor(rep(colnames(z), each = 30), levels = co), z = as.vector(z))
grp <- rep(c("ctrl", "trtA", "trtB"), each = 20)
x <- matrix(rnorm(60 * 200), 60, 200)
x[grp == "trtA", 1:40] <- x[grp == "trtA", 1:40] + 1.2
x[grp == "trtB", 41:80] <- x[grp == "trtB", 41:80] + 1.2
SH$x_pca <- x; SH$group <- grp
ctr <- matrix(c(0, 0, 6, 1, 3, 6, -4, 5, 8, -3), ncol = 2, byrow = TRUE)
SH$emb <- do.call(rbind, lapply(1:5, function(k) data.frame(
  UMAP1 = rnorm(400, ctr[k, 1], runif(1, .6, 1.2)), UMAP2 = rnorm(400, ctr[k, 2], runif(1, .6, 1.2)),
  cluster = paste0("c", k))))
NG <- 5000; stat <- sort(rnorm(NG), decreasing = TRUE)
inset <- rep(FALSE, NG); inset[sample(1:800, 90)] <- TRUE; inset[sample(801:NG, 60)] <- TRUE
w <- abs(stat) * inset
step <- ifelse(inset, w / sum(w), -1 / sum(!inset))
SH$es <- data.frame(rank = 1:NG, running_es = cumsum(step))
SH$hits <- data.frame(rank = which(inset))
terms <- c("OXPHOS", "MYC targets", "E2F targets", "G2M checkpoint", "mTORC1", "IFN-alpha", "DNA repair", "Hypoxia")
SH$enr <- data.frame(term = terms, gene_ratio = sort(runif(8, .05, .35), TRUE),
                     count = sample(15:120, 8), padj = sort(10^-runif(8, 1.5, 9)))
xr <- runif(100, 0, 10)
SH$d_reg <- data.frame(x = c(xr, 9.8), y = c(2 + 0.4 * xr + 0.06 * xr^2 + rnorm(100, 0, 0.3 + 0.12 * xr), 4))
truth_m <- runif(80, 50, 200)
SH$d_ba <- data.frame(a = truth_m + rnorm(80, 0, 6), b = truth_m * 1.03 + rnorm(80, 2, 6))
tt <- c(rexp(150, 1 / 30), rexp(150, 1 / 18)); cens <- runif(300, 0, 60)
SH$d_km <- data.frame(time = pmin(tt, cens), status = as.integer(tt <= cens),
                      arm = rep(c("treatment", "control"), each = 150))
st <- c(paste("Study", LETTERS[1:8]), "Pooled")
est <- c(exp(rnorm(8, log(0.75), 0.15)), 0.76)
sel <- c(runif(8, 0.12, 0.35), 0.06)
SH$fp <- data.frame(study = factor(st, levels = rev(st)), est = est,
                    lo = exp(log(est) - 1.96 * sel), hi = exp(log(est) + 1.96 * sel))
ses <- runif(35, 0.05, 0.6)
ests <- rnorm(35, -0.3 - 0.6 * (ses > 0.35) * 0.5, ses)
SH$meta <- data.frame(est = ests, se = ses)
SH$pooled <- weighted.mean(ests, 1 / ses^2)
cl_ctr <- matrix(c(0, 0, 5, 5, 0, 6, 6, 0), ncol = 2, byrow = TRUE)
SH$x_km <- do.call(rbind, lapply(1:4, function(k) cbind(rnorm(75, cl_ctr[k, 1]), rnorm(75, cl_ctr[k, 2]))))

# ---------------- cards ----------------
card <- function(title, family, when, data, code, setup = NULL, thumb = NULL)
  list(title = title, family = family, when = when, data = data, code = code, setup = setup, thumb = thumb)

cards <- list(
card("ROC curve", "Classifier performance",
 "Compare how well models rank cases across all thresholds, when classes are near balanced or prevalence will change.",
 "roc: fpr, tpr per threshold, one set per model",
'ggplot(roc, aes(fpr, tpr, colour = model)) +
  geom_path() +
  geom_abline(linetype = 2) +
  coord_equal()'),
card("Precision\u2013recall curve", "Classifier performance",
 "Default for imbalanced data: how many positive calls are real. Report average precision next to prevalence.",
 "pr: recall, precision per threshold; prev = prevalence",
'ggplot(pr, aes(recall, precision, colour = model)) +
  geom_step() +
  geom_hline(yintercept = prev, linetype = 2) +
  ylim(0, 1)'),
card("Precision\u2013recall\u2013gain", "Classifier performance",
 "PR analysis where you need a valid area under the curve and safe interpolation (Flach & Kull 2015).",
 "gain(x) = (x \u2212 prev) / ((1 \u2212 prev) \u00b7 x), keep >= 0",
'ggplot(prg, aes(recall_gain, precision_gain)) +
  geom_path() +
  coord_equal(xlim = c(0, 1), ylim = c(0, 1))'),
card("DET curve", "Classifier performance",
 "Compare strong classifiers whose ROC curves crowd the top-left corner; probit axes spread them apart.",
 "det: fpr, fnr = 1 \u2212 tpr (drop 0 and 1)",
'ggplot(det, aes(qnorm(fpr), qnorm(fnr))) +
  geom_path() +
  labs(x = "FPR (probit)", y = "FNR (probit)")'),
card("Threshold plot", "Classifier performance",
 "Pick an operating cutoff by watching precision, recall and F1 trade off. Tune on validation, not test, data.",
 "thr: threshold, metric, value (long format)",
'ggplot(thr, aes(threshold, value, colour = metric)) +
  geom_line()'),
card("Confusion matrix", "Classifier performance",
 "Report results at one chosen threshold, especially multiclass: shows which classes get confused.",
 "cm <- dplyr::count(d, truth, predicted)",
'ggplot(cm, aes(predicted, truth, fill = n)) +
  geom_tile() +
  geom_text(aes(label = n)) +
  scale_fill_gradient(low = "white", high = "steelblue")'),
card("Calibration plot", "Classifier performance",
 "When predicted probabilities drive decisions or risk scores: do they match observed event rates?",
 "df: prob (predicted), y (0/1 outcome)",
'ggplot(df, aes(prob, y)) +
  geom_smooth(method = "loess") +
  geom_abline(linetype = 2) +
  coord_equal(xlim = c(0, 1), ylim = c(0, 1))'),
card("KS plot", "Classifier performance",
 "Quick look at how well a score separates two classes; the largest vertical gap is the KS statistic.",
 "df: score, class (one row per case)",
'ggplot(df, aes(score, colour = class)) +
  stat_ecdf()'),
card("Cumulative gains", "Classifier performance",
 "Screening and triage: what share of positives you catch by working the top x% of a ranked list.",
 "sort by score desc; frac_captured = cumsum(y) / sum(y)",
'ggplot(gain, aes(frac_screened, frac_captured)) +
  geom_line() +
  geom_abline(linetype = 2)'),
card("Lift chart", "Classifier performance",
 "Same question as gains, read as enrichment over random selection at each depth of the list.",
 "lift = frac_captured / frac_screened",
'ggplot(gain, aes(frac_screened, lift)) +
  geom_line() +
  geom_hline(yintercept = 1, linetype = 2)'),
card("Cost curve", "Classifier performance",
 "When costs or class ratios are uncertain: expected cost over all operating conditions; the dual of ROC.",
 "each ROC point is a line; the lower envelope is the curve",
'ggplot(roc_pts) +
  geom_abline(aes(intercept = fpr, slope = 1 - tpr - fpr),
              alpha = 0.3) +
  xlim(0, 1) + ylim(0, 0.5)'),
card("PPV / NPV vs prevalence", "Diagnostic & clinical",
 "Moving a test between populations (screening vs referral): predictive values shift with prevalence.",
 "PPV = se\u00b7p / (se\u00b7p + (1 \u2212 sp)(1 \u2212 p)), long format",
'ggplot(pv, aes(prevalence, value, colour = metric)) +
  geom_line() +
  scale_x_log10()'),
card("Decision curve", "Diagnostic & clinical",
 "Is a clinical model worth using? Net benefit vs treat-all and treat-none across risk thresholds.",
 "NB = TP/n \u2212 FP/n \u00b7 pt/(1 \u2212 pt), long format",
'ggplot(dca, aes(threshold, net_benefit,
                colour = strategy)) +
  geom_line() +
  coord_cartesian(ylim = c(-0.02, NA))'),
card("Learning curve", "Model development",
 "Will more data or a bigger model help? A persistent gap between curves means overfitting.",
 "lc: n, set, score, lo, hi (CV mean and band)",
'ggplot(lc, aes(n, score, colour = set, fill = set)) +
  geom_ribbon(aes(ymin = lo, ymax = hi),
              alpha = 0.2, colour = NA) +
  geom_line()'),
card("Validation curve", "Model development",
 "Tuning one hyperparameter: where the validation score peaks before the model starts to overfit.",
 "vc: param, set, score",
'ggplot(vc, aes(param, score, colour = set)) +
  geom_line() + geom_point() +
  scale_x_log10()'),
card("SHAP summary", "Model interpretation",
 "Explain a black-box model: which features matter and in which direction, sample by sample.",
 "shap: feature, shap, value (scaled feature value)",
'ggplot(shap, aes(shap, reorder(feature, abs(shap)),
                 colour = value)) +
  geom_jitter(height = 0.2, size = 0.5) +
  scale_colour_viridis_c()',
 thumb = quote(list(labs(y = NULL)))),
card("Partial dependence / ICE", "Model interpretation",
 "How predictions change with one feature; individual lines reveal variation the average hides.",
 "ice: id, x, yhat (predictions over a grid of x)",
'ggplot(ice, aes(x, yhat)) +
  geom_line(aes(group = id), alpha = 0.15) +
  stat_summary(fun = mean, geom = "line",
               linewidth = 1.2)'),
card("Volcano plot", "Differential expression",
 "Differential expression or any many-test screen: effect size and significance in one view.",
 "de: log2fc, padj, sig (up / down / ns)",
'ggplot(de, aes(log2fc, -log10(padj), colour = sig)) +
  geom_point(size = 0.5) +
  geom_hline(yintercept = -log10(0.05), linetype = 2) +
  geom_vline(xintercept = c(-1, 1), linetype = 2) +
  scale_colour_manual(values = c("blue", "grey", "red"))'),
card("MA plot", "Differential expression",
 "Check DE results for intensity-dependent bias: fold change against mean expression.",
 "de: base_mean, log2fc (shrunken), sig",
'ggplot(de, aes(log10(base_mean), log2fc, colour = sig)) +
  geom_point(size = 0.5) +
  geom_hline(yintercept = 0) +
  scale_colour_manual(values = c("blue", "grey", "red"))'),
card("P-value histogram", "Hypothesis testing",
 "Sanity check before trusting FDR: expect a flat floor plus a spike near zero.",
 "de: pvalue (raw, all tests)",
'ggplot(de, aes(pvalue)) +
  geom_histogram(binwidth = 0.025, boundary = 0)'),
card("QQ plot of p-values", "GWAS",
 "GWAS or any large set of tests: separate genomic inflation (\u03bbGC) from real signal in the tail.",
 "gwas: p",
'ggplot(gwas, aes(-log10(ppoints(length(p))),
                 -log10(sort(p)))) +
  geom_point(size = 0.5) +
  geom_abline(colour = "red")',
 thumb = quote(list(labs(x = "expected -log10 p", y = "observed -log10 p")))),
card("Manhattan plot", "GWAS",
 "Locate association peaks along the genome; the dashed line is genome-wide significance.",
 "gwas: chr, pos_cum (pos + chromosome offset), p",
'ggplot(gwas, aes(pos_cum, -log10(p),
                 colour = chr %% 2 == 0)) +
  geom_point(size = 0.4) +
  geom_hline(yintercept = -log10(5e-8), linetype = 2)',
 thumb = quote(list(theme(axis.text.x = element_blank())))),
card("Clustered heatmap", "Omics",
 "Show co-varying genes and sample groups at once. Scale rows; choose distance and linkage on purpose.",
 "long: gene, sample, z; levels ordered by hclust()$order",
'ggplot(long, aes(sample, gene, fill = z)) +
  geom_tile() +
  scale_fill_gradient2(low = "blue", high = "red")',
 thumb = quote(list(theme(axis.text = element_blank())))),
card("PCA scores plot", "Dimensionality reduction",
 "First look at any omics matrix: batch effects, outliers and the main group structure.",
 "x_pca: samples \u00d7 features matrix; group",
'pc <- prcomp(x_pca, scale. = TRUE)
ggplot(data.frame(pc$x, group),
       aes(PC1, PC2, colour = group)) +
  geom_point()'),
card("Scree plot", "Dimensionality reduction",
 "Decide how many principal components carry signal before you use them downstream.",
 "pc from prcomp()",
've <- pc$sdev^2 / sum(pc$sdev^2)
ggplot(data.frame(pc = 1:10, ve = ve[1:10]),
       aes(pc, ve)) +
  geom_col() + geom_line() + geom_point()',
 setup = quote(pc <- prcomp(x_pca, scale. = TRUE))),
card("UMAP / t-SNE", "Dimensionality reduction",
 "Show clusters in single-cell or other high-dimensional data. Gaps and sizes between clusters mean little.",
 "emb: UMAP1, UMAP2 from uwot::umap(), cluster",
'ggplot(emb, aes(UMAP1, UMAP2, colour = cluster)) +
  geom_point(size = 0.3) +
  coord_equal() + theme_void()'),
card("GSEA enrichment plot", "Pathway analysis",
 "Show where a gene set concentrates in a ranked list; report NES and FDR with it.",
 "es: rank, running_es; hits: rank of set members",
'ggplot(es, aes(rank, running_es)) +
  geom_line(colour = "darkgreen") +
  geom_hline(yintercept = 0) +
  geom_rug(data = hits, aes(rank), inherit.aes = FALSE)'),
card("Enrichment dot plot", "Pathway analysis",
 "Summarize the top enriched pathways: dot size is gene count, colour is adjusted p.",
 "enr: term, gene_ratio, count, padj",
'ggplot(enr, aes(gene_ratio, reorder(term, gene_ratio),
                size = count, colour = -log10(padj))) +
  geom_point()',
 thumb = quote(list(labs(y = NULL)))),
card("Residuals vs fitted", "Regression diagnostics",
 "First check for any linear model: a curve means a missing term, a funnel means unequal variance.",
 "d_reg: x, y",
'aug <- broom::augment(lm(y ~ x, data = d_reg))
ggplot(aug, aes(.fitted, .resid)) +
  geom_point() + geom_smooth(se = FALSE) +
  geom_hline(yintercept = 0, linetype = 2)'),
card("Normal Q-Q plot", "Regression diagnostics",
 "Do residuals, or any sample, follow the assumed distribution? Watch the tails.",
 "aug from broom::augment(), as above",
'ggplot(aug, aes(sample = .std.resid)) +
  stat_qq() +
  stat_qq_line()',
 setup = quote(aug <- broom::augment(lm(y ~ x, data = d_reg)))),
card("Scale-location plot", "Regression diagnostics",
 "Check constant variance: a rising trend means the spread grows with the fitted value.",
 "aug from broom::augment(), as above",
'ggplot(aug, aes(.fitted, sqrt(abs(.std.resid)))) +
  geom_point() +
  geom_smooth(se = FALSE)',
 setup = quote(aug <- broom::augment(lm(y ~ x, data = d_reg)))),
card("Residuals vs leverage", "Regression diagnostics",
 "Find influential observations that pull the fit; point size shows Cook's distance.",
 "aug from broom::augment(), as above",
'ggplot(aug, aes(.hat, .std.resid, size = .cooksd)) +
  geom_point(alpha = 0.6) +
  geom_hline(yintercept = c(-2, 2), linetype = 2)',
 setup = quote(aug <- broom::augment(lm(y ~ x, data = d_reg)))),
card("Bland\u2013Altman plot", "Method comparison",
 "Compare two measurement methods: bias and limits of agreement. Correlation is not agreement.",
 "d_ba: a, b (same samples, two methods)",
'ba <- transform(d_ba, avg = (a + b) / 2, diff = a - b)
loa <- mean(ba$diff) + c(-1.96, 0, 1.96) * sd(ba$diff)
ggplot(ba, aes(avg, diff)) +
  geom_point() +
  geom_hline(yintercept = loa, linetype = c(2, 1, 2))'),
card("Kaplan\u2013Meier curve", "Survival",
 "Time-to-event outcomes with censoring, by group. Add a number-at-risk table for publication.",
 "d_km: time, status (1 = event), arm",
'km <- survfit(Surv(time, status) ~ arm, data = d_km)
ggplot(broom::tidy(km),
       aes(time, estimate, colour = strata)) +
  geom_step() +
  ylim(0, 1)'),
card("Forest plot", "Meta-analysis",
 "Effect estimates with confidence intervals across studies or subgroups; log scale for ratios.",
 "fp: study, est, lo, hi",
'ggplot(fp, aes(est, study, xmin = lo, xmax = hi)) +
  geom_pointrange() +
  geom_vline(xintercept = 1, linetype = 2) +
  scale_x_log10()'),
card("Funnel plot", "Meta-analysis",
 "Check a meta-analysis for small-study effects or publication bias; look for asymmetry.",
 "meta: est (log OR), se; pooled estimate",
'ggplot(meta, aes(est, se)) +
  geom_point() +
  geom_vline(xintercept = pooled, linetype = 2) +
  scale_y_reverse()'),
card("Elbow plot", "Clustering",
 "Pick k for k-means. Pair it with a silhouette plot, since the elbow is often ambiguous.",
 "x_km: numeric matrix",
'wss <- sapply(1:10, \\(k)
  kmeans(x_km, k, nstart = 10)$tot.withinss)
ggplot(data.frame(k = 1:10, wss), aes(k, wss)) +
  geom_line() + geom_point()'),
card("Silhouette plot", "Clustering",
 "Judge cluster quality: wide bars are well separated, negative bars are likely misassigned.",
 "x_km: matrix; cl <- kmeans(x_km, 4)$cluster",
's <- data.frame(cluster::silhouette(cl, dist(x_km))[, 1:3])
s <- s[order(s$cluster, -s$sil_width), ]
ggplot(s, aes(seq_along(sil_width), sil_width,
              fill = factor(cluster))) +
  geom_col(width = 1) + coord_flip()',
 setup = quote(cl <- kmeans(x_km, 4, nstart = 10)$cluster),
 thumb = quote(list(labs(x = "sample"))))
)

dir.create("build/thumbs", recursive = TRUE, showWarnings = FALSE)
out <- list(); issues <- c()
for (i in seq_along(cards)) {
  cd <- cards[[i]]
  env <- new.env(parent = SH)
  if (!is.null(cd$setup)) eval(cd$setup, env)
  res <- withCallingHandlers(
    tryCatch(eval(parse(text = cd$code), env), error = function(e) { issues <<- c(issues, paste(cd$title, conditionMessage(e))); NULL }),
    warning = function(w) invokeRestart("muffleWarning"),
    message = function(m) invokeRestart("muffleMessage"))
  if (!inherits(res, "ggplot")) { issues <- c(issues, paste(cd$title, "no ggplot")); next }
  p <- res + theme(legend.position = "none", plot.margin = margin(4, 6, 2, 2),
                   axis.title = element_text(size = 9), axis.text = element_text(size = 7.5))
  if (!is.null(cd$thumb)) p <- p + eval(cd$thumb)
  f <- sprintf("build/thumbs/p%02d.png", i)
  ragg::agg_png(f, width = 2.4, height = 1.8, units = "in", res = 300)
  suppressWarnings(suppressMessages(print(p)))
  dev.off()
  ml <- max(nchar(strsplit(cd$code, "\n")[[1]]))
  if (ml > 58) issues <- c(issues, sprintf("%s: line %d chars", cd$title, ml))
  out[[length(out) + 1]] <- list(id = i, title = cd$title, family = cd$family, when = cd$when,
                                 data = cd$data, code = cd$code, img = basename(f))
}
jsonlite::write_json(out, "build/cards.json", auto_unbox = TRUE, pretty = TRUE)
cat(length(out), "cards\n"); cat(issues, sep = "\n")
