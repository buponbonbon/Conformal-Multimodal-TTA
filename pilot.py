"""Paired synthetic audit adapted from run_idea4_stress.py."""
import csv
import numpy as np
from scipy.special import expit


def auroc(y_true, y_score):
    y_true = np.asarray(y_true, dtype=int)
    y_score = np.asarray(y_score, dtype=float)
    pos = y_score[y_true == 1]
    neg = y_score[y_true == 0]
    if len(pos) == 0 or len(neg) == 0:
        return 0.5
    diff = pos[:, None] - neg[None, :]
    return float((np.sum(diff > 0) + 0.5 * np.sum(diff == 0)) / (len(pos) * len(neg)))


def fit_ridge_logreg(X, y, l2=2.0, steps=140, lr=0.25):
    n, d = X.shape
    w = np.zeros(d)
    b = 0.0
    for _ in range(steps):
        p = expit(X @ w + b)
        w -= lr * ((X.T @ (p - y)) / n + l2 * w / n)
        b -= lr * np.mean(p - y)
    return w, b


def transductive_laplacian(Z, logits, lam=0.45, k=8):
    dist = np.sum((Z[:, None, :] - Z[None, :, :]) ** 2, axis=-1)
    W = np.exp(-dist / (np.median(dist) + 1e-6))
    np.fill_diagonal(W, 0.0)
    idx = np.argsort(W, axis=1)[:, :-k]
    for i in range(len(W)):
        W[i, idx[i]] = 0.0
    W = 0.5 * (W + W.T)
    P = W / (W.sum(axis=1, keepdims=True) + 1e-6)
    out = logits.copy()
    for _ in range(5):
        out = (1 - lam) * logits + lam * (P @ out)
    return out


def eval_idea4_stress(seed, regime, source_cal):
    rng = np.random.default_rng(seed)
    d = 12
    w1 = rng.normal(0, 1, d); w1 /= np.linalg.norm(w1)
    w2 = rng.normal(0, 1, d); w2 /= np.linalg.norm(w2)

    def gen_dom(n, s1=0.0, s2=0.0, n1=0.95, n2=0.95, p_pos=0.5, corr_m2=0.0, missing_m2=False):
        y = (rng.random(n) < p_pos).astype(int)
        sgn = 2 * y - 1
        x1 = sgn[:, None] * (1.05 * w1) + s1 + rng.normal(0, n1, (n, d))
        if missing_m2:
            x2 = rng.normal(0, 0.01, (n, d))
        else:
            x2 = sgn[:, None] * (1.0 * w2) + s2 + rng.normal(0, n2, (n, d))
            if corr_m2 > 0:
                # Heavy-tailed / impulsive artifact corruption on a fraction of patients
                mask = rng.random(n) < corr_m2
                x2[mask] = rng.normal(0, 4.0, (mask.sum(), d))
        return x1, x2, y

    x1_tr, x2_tr, y_tr = gen_dom(300)
    mu1, sd1 = x1_tr.mean(0), x1_tr.std(0) + 1e-6
    mu2, sd2 = x2_tr.mean(0), x2_tr.std(0) + 1e-6
    m1_w, m1_b = fit_ridge_logreg((x1_tr - mu1) / sd1, y_tr)
    m2_w, m2_b = fit_ridge_logreg((x2_tr - mu2) / sd2, y_tr)

    if regime == "R1_AsymCorruption":
        # Modality 2 severely corrupted at target hospital (stain/scanner + protocol noise)
        x1_c, x2_c, y_c = gen_dom(60, s1=0.5, s2=1.4, n1=0.95, n2=2.5)
        x1_t, x2_t, y_t = gen_dom(200, s1=0.5, s2=1.4, n1=0.95, n2=2.5)
    elif regime == "R2_ImpulsiveOutlier":
        # 40% of target patients have corrupted modality 2 (e.g. noisy clinical/artifact)
        x1_c, x2_c, y_c = gen_dom(60, s1=0.4, s2=0.3, n1=0.95, n2=1.0, corr_m2=0.40)
        x1_t, x2_t, y_t = gen_dom(200, s1=0.4, s2=0.3, n1=0.95, n2=1.0, corr_m2=0.40)
    elif regime == "R3_ClassImbalance_Shift":
        # Realistic oncology rare-positive shift (15% positive in target vs 50% in source) + shift
        x1_c, x2_c, y_c = gen_dom(80, s1=0.5, s2=1.2, n1=1.0, n2=2.2, p_pos=0.15)
        x1_t, x2_t, y_t = gen_dom(250, s1=0.5, s2=1.2, n1=1.0, n2=2.2, p_pos=0.15)
    elif regime == "R4_BothCorrupted_Equal":
        # Adversarial test: BOTH modalities equally shifted & noisy (should NOT degrade vs LATA/BN!)
        x1_c, x2_c, y_c = gen_dom(60, s1=1.0, s2=1.0, n1=1.5, n2=1.5)
        x1_t, x2_t, y_t = gen_dom(200, s1=1.0, s2=1.0, n1=1.5, n2=1.5)
    elif regime == "R5_MissingModality2":
        # Target hospital completely missing modality 2 (TCGA -> CPTAC / PAD-UFES style)
        x1_c, x2_c, y_c = gen_dom(60, s1=0.5, n1=1.0, missing_m2=True)
        x1_t, x2_t, y_t = gen_dom(200, s1=0.5, n1=1.0, missing_m2=True)

    # Draw after test generation to preserve identical train/test observations.
    if source_cal:
        x1_c, x2_c, y_c = gen_dom(len(y_c))

    nc = len(y_c)
    x1_all = np.vstack([x1_c, x1_t])
    x2_all = np.vstack([x2_c, x2_t])

    # Source-normalized features
    z1_src = (x1_all - mu1) / sd1
    z2_src = (x2_all - mu2) / sd2
    # Strong Baseline 1: BN-Stat TTA (AdaBN) + Equal Fusion
    z1_bn = (x1_all - x1_all.mean(0)) / (x1_all.std(0) + 1e-6)
    z2_bn = (x2_all - x2_all.mean(0)) / (x2_all.std(0) + 1e-6)
    l1_bn = z1_bn @ m1_w + m1_b
    l2_bn = z2_bn @ m2_w + m2_b
    # Proposed Idea 4: Symmetric Cross-Modal Discrepancy-Gated TTA + Symmetric Transductive Conformal
    # Key mechanism: per-sample & domain-level Mahalanobis/variance discrepancy from source stats
    # (1) Domain variance ratio + mean shift in source-normalized space
    # (2) Per-sample OOD energy ||z_m(x)||^2 / d (catches impulsive 40% corruption too!)
    # (3) Missingness detection (var < 0.05 -> weight 0)
    # All computed SYMMETRICALLY across [cal U test] without using labels -> preserves exchangeability!
    e1_sample = np.mean(z1_src ** 2, axis=1)  # ~1.0 in-distribution, >>1.0 when shifted/corrupted
    e2_sample = np.mean(z2_src ** 2, axis=1)
    # Penalize BOTH high energy (shift/noise) and collapsed variance (missing modality)
    v1_dom = np.mean(np.var(z1_src, axis=0))
    v2_dom = np.mean(np.var(z2_src, axis=0))
    miss1 = 0.0 if v1_dom < 0.05 else 1.0
    miss2 = 0.0 if v2_dom < 0.05 else 1.0

    # Symmetric per-sample discrepancy gate
    rel1 = miss1 / (1.0 + np.maximum(0.0, e1_sample - 1.0) + np.maximum(0.0, v1_dom - 1.0))
    rel2 = miss2 / (1.0 + np.maximum(0.0, e2_sample - 1.0) + np.maximum(0.0, v2_dom - 1.0))
    a1 = rel1 / (rel1 + rel2 + 1e-9)
    a2 = rel2 / (rel1 + rel2 + 1e-9)

    L_raw = a1 * l1_bn + a2 * l2_bn
    # Weight graph geometry by mean domain reliability so corrupted modality doesn't pollute k-NN graph!
    g1, g2 = np.sqrt(np.mean(a1)), np.sqrt(np.mean(a2))
    Z_weighted = np.hstack([g1 * z1_bn, g2 * z2_bn])
    L_prop = transductive_laplacian(Z_weighted, L_raw)

    for name, logits in {
        "mean": (l1_bn+l2_bn)/2,
        "first": l1_bn,
        "gate": L_raw,
        "graph": L_prop,
    }.items():
        p = expit(logits)
        scores = np.where(np.r_[y_c,y_t] == 1, 1-p, p)
        k = int(np.ceil((nc+1)*0.9))
        q = np.sort(scores[:nc])[k-1] if k <= nc else np.inf
        size = (p[nc:] <= q).astype(int) + (1-p[nc:] <= q)
        yield (name, auroc(y_t,p[nc:]), np.mean(scores[nc:] <= q),
               size.mean(), np.mean(size == 0), v2_dom)


if __name__ == "__main__":
    regimes = ["R1_AsymCorruption", "R2_ImpulsiveOutlier", "R3_ClassImbalance_Shift",
               "R4_BothCorrupted_Equal", "R5_MissingModality2"]
    with open("paired.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["regime","seed","calibration","method","auc","coverage",
                         "size","empty","variance2"])
        for regime in regimes:
            for seed in range(6001,6031):
                for cal in ["source","target"]:
                    for row in eval_idea4_stress(seed, regime, cal == "source"):
                        writer.writerow([regime,seed,cal,*row])
