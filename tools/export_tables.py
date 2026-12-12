# -*- coding: utf-8 -*-
"""从整合报告 docx 中导出关键结果表为 CSV（供仓库 results/tables 使用）。

用法：
    python tools/export_tables.py "/path/to/研发因子研究_整合报告.docx"

说明：只导出「结果表」，不导出正文与数据；iFinD 原始数据不进仓库。
"""
from __future__ import annotations

import csv
import os
import sys

import docx

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "results", "tables")

# 用表头首行识别表，避免依赖表序号
SIGNATURES = {
    "table1_1_core_conclusions.csv": ("检验维度", "检验命题", "判定"),
    "table4_1_frequency.csv": ("频率", "秩相关", "t 值"),
    "table4_2_robustness.csv": ("检验", "结果", "含义"),
    "table7_2_high_vs_rest.csv": ("信号", "高风险组", "其余", "差"),
    "table7_3_risk_pool.csv": ("基准口径", "频率", "年化超额"),
    "table8_7_failure_mix.csv": ("失效类型", "含义与判据", "口径数"),
}


def norm(s: str) -> str:
    return "".join(s.split())


def main(path: str) -> None:
    d = docx.Document(path)
    os.makedirs(OUT, exist_ok=True)
    found = {}
    for t in d.tables:
        hdr = [norm(c.text) for c in t.rows[0].cells]
        for name, sig in SIGNATURES.items():
            if name in found:
                continue
            if all(norm(s) in hdr for s in sig):
                rows = [[c.text.strip() for c in r.cells] for r in t.rows]
                with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8-sig") as f:
                    csv.writer(f).writerows(rows)
                found[name] = len(rows)
    for name in SIGNATURES:
        print(("OK   " if name in found else "MISS ") + name,
              found.get(name, ""))
    if len(found) != len(SIGNATURES):
        raise SystemExit("有表未匹配到，请检查报告版本")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else
         "/Volumes/学校信息盘/Projects/研发因子/W5/研发因子研究_整合报告.docx")
