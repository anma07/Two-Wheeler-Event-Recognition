"""Evaluate a saved model on any list of rides (same metrics as p7_final_test.py).

    venv_ml/bin/python Code/ML/eval_rides.py --model sensor_model.pkl --runs run_A run_B --tag new_rides
Output: ml_outputs/13_eval/<tag>_<model>.txt (+ confusion png). Needs p4_build_dataset.py to include the rides.
"""
from __future__ import annotations

import argparse
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common.data import load_config, out_dir  # noqa: E402
from common.evaluate import encode_labels, load_dataset, plot_confusion, postprocessed, subset, window_metrics  # noqa: E402


def evaluate(cfg, bundle_path, runs, title):
    bundle = pickle.load(open(bundle_path, "rb"))
    T, classes, name = bundle["T"], bundle["classes"], bundle["name"]
    D = load_dataset(cfg, T)
    meta = D["meta"]
    y, _ = encode_labels(meta, D["feats"], D["feat_names"], len(classes) == 5)
    m = meta.run.isin(runs).to_numpy() & meta.eval_ok.to_numpy() & (y >= 0)
    te = subset(D, m, y)
    P = bundle["model"].predict_proba(te)
    raw = window_metrics(te["y"], P.argmax(1), classes)
    post_p, ev = postprocessed(cfg, te, P, classes)
    post = window_metrics(te["y"], post_p, classes)
    L = [f"MODEL {name} ({Path(bundle_path).name})  -  {title}",
         f"rides: {', '.join(sorted(te['meta'].run.unique()))}   windows: {len(te['y'])}", "",
         f"ACCURACY  (after smoothing + U-turn rule): {post['accuracy']:.1%}",
         f"MACRO-F1  (fair average over the classes): {post['macro_f1']:.3f}",
         f"raw window accuracy (no smoothing):        {raw['accuracy']:.1%}   macro-F1 {raw['macro_f1']:.3f}",
         f"always-'straight' baseline accuracy:       {(te['y'] == classes.index('straight')).mean():.1%}", "",
         f"{'class':15s}{'precision':>10s}{'recall':>8s}{'F1':>7s}{'windows':>9s}   events found"]
    for i, c in enumerate(classes):
        e = ev.get(c)
        es = f"{e['found']}/{e['n_true']} found, {e['n_pred'] - e['correct_pred']} false alarms" if e else "-"
        L.append(f"{c:15s}{post['precision'][c]:10.2f}{post['recall'][c]:8.2f}{post['f1'][c]:7.2f}"
                 f"{int((te['y'] == i).sum()):9d}   {es}")
    L += ["", "confusion matrix (rows = true, cols = predicted):",
          pd.DataFrame(post["cm"], index=classes, columns=classes).to_string()]
    return "\n".join(L), post, raw, ev, classes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="sensor_model.pkl", help="file name in Code/ML/models or a path")
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    cfg = load_config()
    p = Path(a.model) if Path(a.model).exists() else Path(cfg["paths"]["models"]) / a.model
    txt, post, _, _, classes = evaluate(cfg, p, a.runs, a.title or a.tag)
    od = out_dir(cfg, "13_eval")
    stem = f"{a.tag}_{p.stem}"
    (od / f"{stem}.txt").write_text(txt + "\n")
    plot_confusion(post["cm"], classes, od / f"{stem}.png", f"{a.tag} - {p.stem}")
    print(txt + "\n")


if __name__ == "__main__":
    main()
