# -*- coding: utf-8 -*-
"""生成一份合成面板，供仓库 demo 使用（不含任何真实数据）。

真实数据受数据源授权限制不能公开；这里用与真实面板同结构的随机数据，
让 `make demo` 能在没有原始数据的情况下跑通整条计算链路。

列说明：
    code      股票代码（6 位）
    ym        月份 YYYY-MM
    f2        研发费用 / 总市值（因子值）
    fwd_ret   次月复权收益
    mcap      月末总市值（元）
    industry  申万一级行业
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "data_sample", "panel_sample.csv")

INDUSTRIES = ["机械设备", "医药生物", "电子", "计算机", "基础化工", "电力设备", "国防军工", "通信"]


def main(n_stocks: int = 300, n_months: int = 42, seed: int = 42) -> None:
    rng = np.random.default_rng(seed)
    codes = [f"{i:06d}" for i in range(1, n_stocks + 1)]
    months = pd.period_range("2023-05", periods=n_months, freq="M").strftime("%Y-%m").tolist()
    ind = {c: INDUSTRIES[i % len(INDUSTRIES)] for i, c in enumerate(codes)}

    rows = []
    for m in months:
        # 截面内 f2 服从对数正态，模拟"研发/市值"的右偏分布
        f2 = np.exp(rng.normal(-4.6, 0.8, n_stocks))
        z = (f2 - f2.mean()) / f2.std()
        noise = rng.normal(0, 0.075, n_stocks)
        # 次月收益：与因子正相关（分层单调），并带一个逐年衰减的系数
        year_idx = months.index(m) // 12
        decay = max(0.35, 1.0 - 0.22 * year_idx)
        fwd = 0.010 + 0.011 * decay * z + noise
        mcap = np.exp(rng.normal(22.5, 1.1, n_stocks))
        for c, f, r, mc in zip(codes, f2, fwd, mcap):
            rows.append((c, m, float(f), float(r), float(mc), ind[c]))

    df = pd.DataFrame(rows, columns=["code", "ym", "f2", "fwd_ret", "mcap", "industry"])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, encoding="utf-8-sig")
    print(f"saved {OUT}: {len(df):,} rows, {df.ym.nunique()} months, {df.code.nunique()} stocks")


if __name__ == "__main__":
    main()
