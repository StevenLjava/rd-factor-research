# -*- coding: utf-8 -*-
"""Demo：在合成面板上重跑「十分位分层 + 组序秩相关」这一条核心链路。

真实研究里这一节对应第六章 6.2：
    每月按研发市值比把全池切十组 → 组内等权 → 算相对全池等权的超额 →
    全样本均值 + 逐年 D1/D10 端点 → 组序秩相关判断单调性

用法：
    python src/demo_deciles.py                     # 用 data_sample/panel_sample.csv
    python src/demo_deciles.py --panel 真实面板.csv  # 换成本地面板可复现真实结论
输出：
    build/demo_deciles.png
"""
from __future__ import annotations

import argparse
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK, NAVY, RED, GREEN = "#1a1a1a", "#1F3B57", "#B03A2E", "#1E7B4F"
plt.rcParams.update({
    "font.family": ["PingFang HK", "Hiragino Sans GB", "Arial Unicode MS"],
    "font.size": 9, "axes.unicode_minus": False,
    "figure.dpi": 300, "savefig.dpi": 300,
})


def load(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, dtype={"code": str})
    df["ym"] = df["ym"].astype(str)
    df = df.dropna(subset=["f2", "fwd_ret"])
    df = df[(df.fwd_ret > -0.95) & (df.fwd_ret < 3.0)]
    return df


def deciles(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["grp"] = (df.groupby("ym")["f2"].rank(method="first", pct=True)
                 .mul(10).apply(np.ceil).clip(1, 10).astype(int))
    df["base"] = df.groupby("ym")["fwd_ret"].transform("mean")
    df["exc"] = df["fwd_ret"] - df["base"]
    return df


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", default=os.path.join(BASE, "data_sample", "panel_sample.csv"))
    args = ap.parse_args()

    df = deciles(load(args.panel))
    piv = df.pivot_table(index="ym", columns="grp", values="exc", aggfunc="mean")
    mean = piv.mean() * 100
    spread = piv[10].mean() - piv[1].mean()

    piv["year"] = piv.index.str[:4]
    by_year = piv.groupby("year").mean() * 100

    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(6.3, 4.3),
                                  gridspec_kw={"height_ratios": [1.35, 1]})
    ks = list(range(1, 11))
    colors = [GREEN if k == 1 else RED if k == 10 else "#C9CED4" for k in ks]
    bars = ax.bar(ks, mean.values, color=colors, width=0.66, zorder=3)
    for b, v in zip(bars, mean.values):
        ax.text(b.get_x() + b.get_width() / 2, v + (0.03 if v >= 0 else -0.03),
                f"{v:+.2f}", ha="center", va="bottom" if v >= 0 else "top", fontsize=7.5)
    ax.axhline(0, color=INK, linewidth=0.8)
    ax.set_xticks(ks)
    ax.set_xticklabels([f"D{k}" for k in ks])
    ax.set_ylabel("月均超额（%）")
    ax.set_title(f"十分位结构：多空 {spread * 100:+.2f}%/月（合成数据）", fontsize=10)
    ax.grid(axis="y", color="#DCDCDC", linewidth=0.8, zorder=0)

    ax2.plot(by_year.index, by_year[1].values, marker="o", color=GREEN, label="D1（最低）")
    ax2.plot(by_year.index, by_year[10].values, marker="s", color=RED, label="D10（最高）")
    ax2.axhline(0, color=INK, linewidth=0.8)
    ax2.set_ylabel("逐年均值（%）")
    ax2.legend(frameon=False, fontsize=8)
    ax2.grid(axis="y", color="#DCDCDC", linewidth=0.8)

    out = os.path.join(BASE, "build")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "demo_deciles.png")
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    print(f"窗口 {len(piv)} 个月，多空 {spread * 100:+.2f}%/月")
    print(mean.round(2).to_string())
    print("图：", path)


if __name__ == "__main__":
    main()
