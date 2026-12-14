"""ST1. Chạy từ thư mục dự án bằng python -m stretch.tune_trust."""
import numpy as np

from lib.io import load_pack
from lib.model import train_detector_head
from run import ALPHAS, MAX_DAY_DROP, MY_DATA
from starter import audit, curation, label_trust, mixing, sim_adapt


def tune(gen):
    candidates = []
    for i in range(30, 91, 5):
        for s in range(30, 91, 5):
            keep, stats = label_trust.filter_label_trust(gen, i / 100, s / 100)
            quality = label_trust.audit_filter_quality(keep, gen["audit_mask"], gen["audit_is_clean"])
            if quality["clean_precision_kept"] >= 0.98:
                candidates.append((quality["kept_in_audit"], stats["kept"], i, s))
    if not candidates:
        raise ValueError("Không có cặp ngưỡng đạt precision 98%")
    _, _, i, s = max(candidates)
    return i / 100, s / 100


def prepare(pack, iou=0.60, score=0.55):
    r, g, s = pack.real, pack.gen, pack.sim
    val = r["honest_val_mask"].astype(bool)
    keep, stats = label_trust.filter_label_trust(g, iou, score)
    quality = label_trust.audit_filter_quality(keep, g["audit_mask"], g["audit_is_clean"])
    keep, _ = curation.dedup_and_decontaminate(g["emb"], keep, r["emb"][val])
    x, y, _ = sim_adapt.sanitize_sim_pool(s["emb"], s["label"])
    gap = sim_adapt.estimate_real_gap(x, r["unlabeled_night_rain_emb"])
    sim = sim_adapt.apply_targeted_dr(x, gap, seed=12)
    print(iou, score, stats["kept"], quality, "gen sạch", keep.sum())
    return np.vstack((g["emb"][keep], sim)), np.concatenate((g["label"][keep], y))


def sweep(r, x, y):
    val = r["honest_val_mask"].astype(bool)
    rows = []
    for alpha in ALPHAS:
        batch = mixing.make_same_budget_mix(r["emb"][~val], r["label"][~val], x, y, alpha)
        assert np.isclose(batch[2].sum(), (~val).sum())
        head = train_detector_head(*batch)
        p = head.predict_proba(r["emb"][val])
        m = audit.slice_metrics(r["label"][val], p, r["slice_id"][val])["per_slice"]
        rows.append(dict(alpha=alpha, night_rain_recall=m["night_rain"]["recall"],
                         day_clear_recall=m["day_clear"]["recall"], day_clear_f1=m["day_clear"]["f1"]))
    choice = mixing.select_mix_ratio(rows, MAX_DAY_DROP)
    print("α*, Recall đêm mưa", choice["selected_alpha"], choice["selected_night_rain_recall"])
    return rows


if __name__ == "__main__":
    pack = load_pack(MY_DATA)
    for pair in [(0.60, 0.55), tune(pack.gen)]:
        sweep(pack.real, *prepare(pack, *pair))
