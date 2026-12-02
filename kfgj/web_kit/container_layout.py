#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
container_layout.py — 通过容器名获取布局(XML 设计态 × DOM 渲染态对照)。

设计与布局测试收尾用:给定 frm/cptx 里的容器控件名(canvas_sc / 多维度明细 /
cardlayout0_c / tabpane0 / rHIframe0 …),输出
  ① XML 设计态 BoundsWidget(x/y/w/h + 控件类);
  ② 浏览器渲染态 getBoundingClientRect + 关键 inline style;
  ③ 逐轴缩放比(DOM/XML)——自适应/裁切/空白问题的断点定位。
定位顺序: id 前缀(大写) → widgetName 属性 → 类名启发(绝对画布/卡片/页签/iframe,多命中取面积最大)。
中文业务名常挂在无 DOM id 的包装件上(如 多维度明细),先用 --list 看全部容器名,
再查其内层引擎名(cardlayout0_c/tabpane0/rHIframeN)。

用法:
  python container_layout.py <frm|cptx绝对路径|完整URL> --names canvas_sc cardlayout0_c tabpane0
        [--params para_bu=BU1 para_version=OBP1 ...] [--query] [--wait 8000]
        [--chain] [--list] [--viewport 1280x720] [--timeout 60]
  --list    仅列模板内全部 BoundsWidget(名/类/设计边界),不起浏览器
  --query   页面就绪后点「查询」(查询前不显示的报表必用;必选参数用 --params 预填)
  --chain   对第一个命中的容器追加祖先链(form→body→画布→…→容器)

报告: ~/.fr_dev_kit/runs/containerlayout/<时间戳>/report.md
退出码: 0=全部命中 / 2=部分命中 / 1=全未命中或出错(与 fr_check 对齐)

引擎背景(SEAL-20261202_1215-e6c4,年度对比画布校准轮实证):
  frm 绝对画布子件渲染 = 子件XML × 容器/(canvas_sc BoundsAttr × ResolutionScalingAttr),
  逐轴独立;canvas_sc XML=缩放分母、Center <Size>=自适应设计盒,两者勿随意改。
"""

try:
    import sys as _sys
    for _s in (_sys.stdout, _sys.stderr):
        if _s is not None and hasattr(_s, "reconfigure"):
            try:
                _s.reconfigure(errors="replace")
            except Exception:
                pass
except Exception:
    pass

import argparse
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from urllib.parse import quote, urlencode

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

FR_HOST = os.environ.get("FR_HOST", "http://localhost:8075")
FR_USER = os.environ.get("FR_USER", "admin")
FR_PWD = os.environ.get("FR_PASSWORD", "admin")

CLASS_HINTS = [  # 类名启发:控件类 → DOM 选择器(多命中取面积最大)
    ("WAbsoluteLayout", ".fr-absolutelayout"),
    ("WCardLayout", ".fr-quick-form-card-layout"),
    ("WTabFitLayout", ".fr-quick-adaptive-layout"),
    ("RHIframe", "iframe"),
]


def _runs_dir():
    base = os.path.join(os.path.expanduser("~"), ".fr_dev_kit", "runs", "containerlayout")
    os.makedirs(base, exist_ok=True)
    return base


# ---------------- XML 设计态 ----------------

def parse_xml_widgets(path):
    """返回 [(widgetName, 控件类简称, x,y,w,h)],仅 BoundsWidget 直接 BoundsAttr(自名件)。"""
    try:
        raw = open(path, "rb").read().decode("utf-8", errors="replace")
    except Exception as e:
        raise SystemExit("读取模板失败: %s (%s)" % (path, e))
    try:
        root = ET.fromstring(raw)
    except Exception as e:
        raise SystemExit("XML 解析失败: %s (%s)" % (path, e))
    out = []
    def walk(el):
        for c in el:
            if c.tag == "Widget" and "BoundsWidget" in (c.get("class") or ""):
                ba = c.find("BoundsAttr")
                names = [w.get("name") for w in c.iter("WidgetName") if w.get("name")]
                if names and ba is not None:
                    cls = ""
                    inner = c.find("InnerWidget")
                    if inner is not None:
                        cls = (inner.get("class") or "").split(".")[-1]
                    out.append((names[0], cls, ba.get("x"), ba.get("y"),
                                ba.get("width"), ba.get("height")))
            walk(c)
    walk(root)
    return out


def find_design(widgets, name):
    low = name.lower()
    for wn, cls, x, y, w, h in widgets:
        if wn.lower() == low:
            return (wn, cls, x, y, w, h)
    return None


# ---------------- DOM 渲染态 ----------------

LOCATE_JS = """
(name) => {
  const box = (el) => { const r = el.getBoundingClientRect();
    return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height)}; };
  const cands = [];
  const up = name.toUpperCase();
  const push = (el, how) => { if (el && el.tagName !== "HTML" && el.tagName !== "BODY")
    cands.push({how, el, area: el.getBoundingClientRect().width * el.getBoundingClientRect().height}); };
  // ① id 前缀(大写,如 cardlayout0_c → CARDLAYOUT0_C…)
  for (const e of document.querySelectorAll('[id^="' + up + '"]')) push(e, "id^=" + up);
  // ② id/attr 精确与 widgetName 属性
  for (const e of document.querySelectorAll('[id="' + name + '"], [widgetName="' + name + '"], [widgetname="' + name + '"]'))
    push(e, "exact");
  if (!cands.length) {
    // ③ 全文属性兜底(含中文)
    for (const e of document.querySelectorAll("*")) {
      if ((e.id || "").includes(name) || e.getAttribute("widgetName") === name) push(e, "contains");
    }
  }
  if (!cands.length) return null;
  cands.sort((a, b) => a.area - b.area);
  const best = cands[cands.length - 1];
  const r = box(best.el);
  r.how = best.how;
  r.style = (best.el.getAttribute("style") || "").replace(/;\\s*/g, "; ").slice(0, 180);
  r.cls = (best.el.className + "").replace(/\\s+/g, ".").slice(0, 70);
  r.tag = best.el.tagName;
  return r;
}
"""

CLASS_LOCATE_JS = """
(sel) => {
  const els = [...document.querySelectorAll(sel)];
  if (!els.length) return null;
  els.sort((a, b) => b.getBoundingClientRect().width * b.getBoundingClientRect().height
              - a.getBoundingClientRect().width * a.getBoundingClientRect().height);
  const el = els[0];
  const r = el.getBoundingClientRect();
  return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
          how: "class " + sel, tag: el.tagName,
          cls: (el.className + "").replace(/\\s+/g, ".").slice(0, 70),
          style: (el.getAttribute("style") || "").slice(0, 180)};
}
"""

CHAIN_JS = """
() => {
  const f = document.querySelector("iframe");
  const start = f || document.querySelector(".fr-absolutelayout");
  if (!start) return [];
  const out = []; let el = start;
  while (el && el !== document.documentElement) {
    const r = el.getBoundingClientRect();
    out.push({tag: el.tagName, id: (el.id || "").slice(0, 36),
              cls: (el.className + "").replace(/\\s+/g, ".").slice(0, 64),
              x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height)});
    el = el.parentElement;
  }
  return out;
}
"""


def view_url(target, params):
    if target.startswith("http"):
        url = target
    else:
        base = os.path.basename(target)
        if target.lower().endswith(".frm"):
            route = "/webroot/decision/view/form?viewlet="
        else:
            route = "/webroot/decision/view/report?viewlet="
        rel = _reportlets_rel(target)
        if not rel:
            raise SystemExit("无法定位模板相对 reportlets 路径,或直接传完整 URL")
        url = FR_HOST + route + quote(rel)
    if params:
        url += ("&" if "?" in url else "?") + urlencode(params)
    return url


def _reportlets_rel(path):
    p = os.path.abspath(path).replace("\\", "/")
    m = re.search(r"(?i)reportlets/(.+)$", p)
    return m.group(1) if m else None


def run_probe(args, widgets):
    from playwright.sync_api import sync_playwright
    import kit_core

    params = dict(kv.split("=", 1) for kv in args.params)
    url = view_url(args.target, params)
    results, chain, notes = [], [], ["URL: " + url]
    vw, vh = (int(x) for x in args.viewport.lower().split("x"))

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": vw, "height": vh})
        page = ctx.new_page()
        page.goto(url, timeout=args.timeout * 1000, wait_until="domcontentloaded")
        try:
            page.wait_for_load_state("load", timeout=args.timeout * 1000)
        except Exception:
            pass
        if kit_core.looks_like_login(page):
            if kit_core.login_jsonp(ctx, FR_HOST, FR_USER, FR_PWD):
                notes.append("JSONP 登录成功")
                page.goto(url, timeout=args.timeout * 1000, wait_until="domcontentloaded")
            else:
                notes.append("WARN: JSONP 登录失败")
        page.wait_for_timeout(args.wait)
        if args.query:
            try:
                btn = page.get_by_role("button", name="查询")
                if btn.count() == 1:
                    btn.click()
                    notes.append("已点击「查询」")
                    page.wait_for_timeout(max(args.wait, 8000))
            except Exception as e:
                notes.append("WARN: 查询点击失败: %s" % e)

        for name in args.names:
            design = find_design(widgets, name)
            dom = None
            try:
                dom = page.evaluate(LOCATE_JS, name)
            except Exception:
                dom = None
            if dom is None and design and design[1]:
                for cls_key, sel in CLASS_HINTS:
                    if cls_key.lower() in design[1].lower():
                        try:
                            dom = page.evaluate(CLASS_LOCATE_JS, sel)
                        except Exception:
                            dom = None
                        if dom:
                            break
            results.append({"name": name, "design": design, "dom": dom})
        if args.chain and results:
            try:
                chain = page.evaluate(CHAIN_JS)
            except Exception:
                chain = []
        browser.close()
    return results, chain, notes, url


def fmt_row(r):
    name = r["name"]
    d = r["design"]
    m = r["dom"]
    if d:
        ds = "%s(%s,%s,%s×%s)" % (d[1] or "?", d[2], d[3], d[4], d[5])
    else:
        ds = "XML未找到"
    if m:
        ms = "DOM(%s,%s,%s×%s) via %s" % (m["x"], m["y"], m["w"], m["h"], m["how"])
    else:
        ms = "DOM未找到"
    ratio = ""
    if d and m and d[4] and d[5]:
        try:
            ratio = "scale %.3f / %.3f" % (m["w"] / float(d[4]), m["h"] / float(d[5]))
        except Exception:
            ratio = ""
    return "%-22s | %-38s | %-46s | %s" % (name, ds, ms, ratio)


def main():
    ap = argparse.ArgumentParser(description="通过容器名获取布局(XML×DOM 对照)")
    ap.add_argument("target", help="frm/cptx 绝对路径或完整 URL")
    ap.add_argument("--names", nargs="+", default=[], help="容器控件名")
    ap.add_argument("--params", nargs="*", default=[], help="URL 参数 k=v(必选参数预填)")
    ap.add_argument("--query", action="store_true", help="点「查询」(查询前不显示页必用)")
    ap.add_argument("--wait", type=int, default=6000, help="页面就绪等待 ms(默认6000)")
    ap.add_argument("--chain", action="store_true", help="输出容器祖先链")
    ap.add_argument("--list", action="store_true", help="仅列模板全部容器名(不起浏览器)")
    ap.add_argument("--viewport", default="1280x720")
    ap.add_argument("--timeout", type=int, default=60)
    args = ap.parse_args()

    is_file = not args.target.startswith("http")
    widgets = parse_xml_widgets(args.target) if is_file else []

    if args.list:
        print("== %s 全部 BoundsWidget ==" % os.path.basename(args.target))
        for wn, cls, x, y, w, h in widgets:
            print("  %-30s %-22s (%s,%s,%s×%s)" % (wn, cls, x, y, w, h))
        return 0

    if not args.names:
        print("未给 --names;先用 --list 查看可用容器名")
        return 1

    results, chain, notes, url = run_probe(args, widgets)
    out_dir = os.path.join(_runs_dir(), datetime.now().strftime("%Y%m%d_%H%M%S"))
    os.makedirs(out_dir, exist_ok=True)

    lines = ["# 容器布局对照(%s)" % datetime.now().strftime("%F %T"), ""]
    lines += ["- " + n for n in notes]
    lines += ["", "视口: %s" % args.viewport, "",
              "| 容器 | XML设计态 | DOM渲染态 | 逐轴比 |", "|---|---|---|---|"]
    for r in results:
        d, m = r["design"], r["dom"]
        ds = ("%s(%s,%s,%s×%s)" % (d[1] or "?", d[2], d[3], d[4], d[5])) if d else "—"
        ms = ("(%s,%s,%s×%s) via %s" % (m["x"], m["y"], m["w"], m["h"], m["how"])) if m else "—"
        sc = ""
        if d and m:
            try:
                sc = "%.3f / %.3f" % (m["w"] / float(d[4]), m["h"] / float(d[5]))
            except Exception:
                pass
        lines.append("| %s | `%s` | `%s` | %s |" % (r["name"], ds, ms, sc))
    if chain:
        lines += ["", "## 祖先链(首个 iframe/画布自底向上)", ""]
        for c in chain:
            lines.append("- <%s id=%s cls=%s> (%s,%s,%s×%s)" %
                         (c["tag"], c["id"], c["cls"], c["x"], c["y"], c["w"], c["h"]))

    report = "\n".join(lines)
    rp = os.path.join(out_dir, "report.md")
    open(rp, "w", encoding="utf-8").write(report + "\n")
    print(report)
    print("\n报告: %s" % rp)

    hit = sum(1 for r in results if r["dom"] or r["design"])
    if hit == len(results):
        return 0
    if hit:
        return 2
    return 1


if __name__ == "__main__":
    sys.exit(main())
