"""ST2. Chạy bằng python -m stretch.hard_mining."""
import numpy as np

from lib.io import load_pack
from lib.model import train_detector_head
from run import MY_DATA
from stretch.tune_trust import prepare, sweep


def main():
    pack = load_pack(MY_DATA)
    r = pack.real
    train = ~r["honest_val_mask"].astype(bool)
    v1 = train_detector_head(r["emb"][train], r["label"][train])
    x, y = prepare(pack)
    k = len(y) // 2
    distance = np.abs(v1.predict_proba(x) - 0.5)
    hard = np.argsort(distance, kind="stable")[:k]
    random = np.random.default_rng(12).choice(len(y), size=k, replace=False)
    for name, idx in [("random", random), ("hard", hard)]:
        print(name, k, "khoảng cách trung bình", distance[idx].mean())
        for row in sweep(r, x[idx], y[idx]):
            print(*(round(v, 4) for v in row.values()))


if __name__ == "__main__":
    main()
