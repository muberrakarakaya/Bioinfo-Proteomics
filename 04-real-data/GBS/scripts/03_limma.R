# 03_limma.R -- limma differential abundance for GBS data
# Replicates the three contrasts from:
#   NeRveLabBCN/GBS-Proteomics
#
# Input : 04-real-data/GBS/results/tables/GBS_log2.csv
# Output: 04-real-data/GBS/results/tables/limma_*_own.csv
#
# Run: Rscript 04-real-data/GBS/scripts/03_limma.R

suppressPackageStartupMessages({
  library(limma)
  library(dplyr)
})

IN  <- "04-real-data/GBS/results/tables/GBS_log2.csv"
OUT <- "04-real-data/GBS/results/tables"

cat("=============================================\n")
cat(" limma analysis -- GBS\n")
cat("=============================================\n\n")

# 1. Load data
df <- read.csv(IN, check.names = FALSE)
meta_cols    <- c("SampleId", "Age", "Sex", "Group", "matching_ID")
protein_cols <- setdiff(colnames(df), meta_cols)

cat("[1/4] Loaded data\n")
cat(sprintf("      Samples  : %d\n", nrow(df)))
cat(sprintf("      Proteins : %d\n", length(protein_cols)))
cat(sprintf("      Groups   : %s\n\n",
            paste(names(table(df$Group)), table(df$Group),
                  sep = "=", collapse = ", ")))

# ======================================================================
# ANALYSIS 1: Acute vs Recovery (paired, block on matching_ID)
# ======================================================================
cat("[2/4] Analysis 1: Acute vs Recovery (paired)\n")

dat_AR <- df[df$Group %in% c("GBS_Acute", "GBS_Recovery"), ]
dat_AR$Group <- factor(dat_AR$Group, levels = c("GBS_Acute", "GBS_Recovery"))
dat_AR$matching_ID <- factor(dat_AR$matching_ID)

expr_AR <- t(as.matrix(dat_AR[, protein_cols]))

design_AR <- model.matrix(~ 0 + Group, data = dat_AR)
colnames(design_AR) <- sub("^Group", "", colnames(design_AR))

# Estimate intra-block correlation (required when using block)
corfit_AR <- duplicateCorrelation(expr_AR, design_AR,
                                  block = dat_AR$matching_ID)
cat(sprintf("      Consensus correlation: %.3f\n", corfit_AR$consensus))

fit_AR <- lmFit(expr_AR, design_AR,
                block = dat_AR$matching_ID,
                correlation = corfit_AR$consensus)

# Define the contrast: Acute - Recovery
contrast_AR <- makeContrasts(GBS_Acute - GBS_Recovery, levels = design_AR)
fit_AR_contrast <- contrasts.fit(fit_AR, contrast_AR)
fit_AR_contrast <- eBayes(fit_AR_contrast)

res_AR <- topTable(fit_AR_contrast, coef = 1, number = Inf,
                   adjust.method = "BH")
res_AR$AptName <- rownames(res_AR)

write.csv(res_AR, file.path(OUT, "limma_acute_vs_recovery_own.csv"),
          row.names = FALSE)
cat(sprintf("      Saved   : %s\n", "limma_acute_vs_recovery_own.csv"))
cat(sprintf("      Sig (FDR<0.05 & |logFC|>1): %d\n\n",
            sum(res_AR$adj.P.Val < 0.05 & abs(res_AR$logFC) > 1)))

# ======================================================================
# ANALYSIS 2: Acute vs Healthy (covariate-adjusted)
# ======================================================================
cat("[3/4] Analysis 2: Acute vs Healthy (covariate-adjusted)\n")

dat_AH <- df[df$Group %in% c("GBS_Acute", "Healthy_Control"), ]
dat_AH$Group <- factor(dat_AH$Group,
                       levels = c("Healthy_Control", "GBS_Acute"))

expr_AH <- t(as.matrix(dat_AH[, protein_cols]))

design_AH <- model.matrix(~ Group + Age + Sex, data = dat_AH)

fit_AH <- lmFit(expr_AH, design_AH)
fit_AH <- eBayes(fit_AH)

res_AH <- topTable(fit_AH, coef = "GroupGBS_Acute",
                   number = Inf, adjust.method = "BH")
res_AH$AptName <- rownames(res_AH)

write.csv(res_AH, file.path(OUT, "limma_acute_vs_healthy_own.csv"),
          row.names = FALSE)
cat(sprintf("      Saved   : %s\n", "limma_acute_vs_healthy_own.csv"))
cat(sprintf("      Sig (FDR<0.05 & |logFC|>1): %d\n\n",
            sum(res_AH$adj.P.Val < 0.05 & abs(res_AH$logFC) > 1)))

# ======================================================================
# ANALYSIS 3: Recovery vs Healthy (covariate-adjusted)
# ======================================================================
cat("[4/4] Analysis 3: Recovery vs Healthy (covariate-adjusted)\n")

dat_RH <- df[df$Group %in% c("GBS_Recovery", "Healthy_Control"), ]
dat_RH$Group <- factor(dat_RH$Group,
                       levels = c("Healthy_Control", "GBS_Recovery"))

expr_RH <- t(as.matrix(dat_RH[, protein_cols]))

design_RH <- model.matrix(~ Group + Age + Sex, data = dat_RH)

fit_RH <- lmFit(expr_RH, design_RH)
fit_RH <- eBayes(fit_RH)

res_RH <- topTable(fit_RH, coef = "GroupGBS_Recovery",
                   number = Inf, adjust.method = "BH")
res_RH$AptName <- rownames(res_RH)

write.csv(res_RH, file.path(OUT, "limma_recovery_vs_healthy_own.csv"),
          row.names = FALSE)
cat(sprintf("      Saved   : %s\n", "limma_recovery_vs_healthy_own.csv"))
cat(sprintf("      Sig (FDR<0.05 & |logFC|>1): %d\n\n",
            sum(res_RH$adj.P.Val < 0.05 & abs(res_RH$logFC) > 1)))

cat("=============================================\n")
cat(" Done.\n")
cat("=============================================\n")
