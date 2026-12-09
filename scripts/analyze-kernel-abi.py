#!/usr/bin/env python3
"""Forensic OpenWrt vermagic analysis; never modifies input configurations.

OpenWrt 22.03 computes LINUX_VERMAGIC as MD5 over sorted lines matching
CONFIG_*=[ym] in Linux .config.set, including a final newline.
The router's /proc/config.gz is a useful reference, but is NOT assumed to be
the original pre-normalization .config.set.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, re
from pathlib import Path

LINE = re.compile(r"^(CONFIG_[A-Za-z0-9_]+)=(.*)$")
UNSET = re.compile(r"^# (CONFIG_[A-Za-z0-9_]+) is not set$")

def read_config(path: Path) -> dict[str, str]:
    out = {}
    for raw in path.read_text(errors="replace").splitlines():
        m = LINE.match(raw)
        if m:
            out[m.group(1)] = m.group(2)
            continue
        m = UNSET.match(raw)
        if m:
            out[m.group(1)] = "n"
    return out

def active(config: dict[str, str]) -> list[str]:
    return sorted(f"{k}={v}" for k, v in config.items() if v in ("y", "m"))

def digest(lines: list[str]) -> str:
    payload = ("\n".join(sorted(lines)) + "\n").encode()
    return hashlib.md5(payload).hexdigest()

def enabled_map(config):
    return {k:v for k,v in config.items() if v in ("y","m")}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--router-config", required=True, type=Path,
                    help="Captured router /proc/config.gz after decompression")
    ap.add_argument("--ci-config-set", required=True, type=Path,
                    help="Exact CI Linux .config.set used by OpenWrt")
    ap.add_argument("--target-config", type=Path, help="CI .config.target provenance input")
    ap.add_argument("--override-config", type=Path, help="CI .config.override provenance input")
    ap.add_argument("--expected", default="bcd3946ab03a646ea54610bdb622252d")
    ap.add_argument("--out", default="abi-forensics")
    args = ap.parse_args()
    router, ci = read_config(args.router_config), read_config(args.ci_config_set)
    ractive, cactive = active(router), active(ci)
    rm, cm = enabled_map(router), enabled_map(ci)
    names = sorted(set(rm) | set(cm))
    delta = [(n, rm.get(n, "<not-enabled>"), cm.get(n, "<not-enabled>"))
             for n in names if rm.get(n) != cm.get(n)]
    actual = digest(cactive)
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)

    # Controlled one-option-at-a-time sensitivity checks. These are diagnostic
    # candidates only: router runtime config is not an authoritative .config.set.
    candidates = []
    for name, rv, cv in delta:
        trial = dict(cm)
        if rv == "<not-enabled>":
            trial.pop(name, None)
        else:
            trial[name] = rv
        h = digest([f"{k}={v}" for k,v in trial.items()])
        candidates.append({"symbol":name,"router_runtime":rv,"ci_config_set":cv,
                           "candidate_hash":h,"matches_expected":h == args.expected})
    candidates.sort(key=lambda x:(not x["matches_expected"],x["symbol"]))

    provenance = []
    if args.target_config or args.override_config:
        target = read_config(args.target_config) if args.target_config else {}
        override = read_config(args.override_config) if args.override_config else {}
        tm, om = enabled_map(target), enabled_map(override)
        for name, rv, cv in delta:
            provenance.append({
                "symbol": name, "router_runtime": rv, "ci_config_set": cv,
                "in_config_target": tm.get(name) == cv and cv in ("y", "m"),
                "in_config_override": om.get(name) == cv and cv in ("y", "m"),
                "target_value": tm.get(name, "<not-enabled>"),
                "override_value": om.get(name, "<not-enabled>")
            })
        with (out/"config-source-provenance.csv").open("w", newline="") as f:
            fields=["symbol","router_runtime","ci_config_set","in_config_target","in_config_override","target_value","override_value"]
            w=csv.DictWriter(f, fieldnames=fields)
            w.writeheader(); w.writerows(provenance)


    with (out/"active-differences.csv").open("w", newline="") as f:
        w=csv.writer(f); w.writerow(["symbol","router_runtime","ci_config_set"]); w.writerows(delta)
    (out/"single-change-candidates.json").write_text(json.dumps(candidates,indent=2)+"\n")
    summary = {
      "expected_abi":args.expected,
      "ci_config_set_hash":actual,
      "ci_hash_matches_expected":actual == args.expected,
      "router_runtime_enabled_count":len(ractive),
      "ci_config_set_enabled_count":len(cactive),
      "active_symbol_differences":len(delta),
      "single_change_candidate_count":len(candidates),
      "single_change_matches":[x for x in candidates if x["matches_expected"]],
      "config_source_provenance": {
        "symbols_reported":len(provenance),
        "present_in_target":sum(x["in_config_target"] for x in provenance),
        "present_in_override":sum(x["in_config_override"] for x in provenance),
        "present_in_both":sum(x["in_config_target"] and x["in_config_override"] for x in provenance)
      } if provenance else None,
      "critical_interpretation":"Router /proc/config.gz is not the original .config.set. Single-change results are sensitivity diagnostics, not proof of the router's original build inputs.",
      "hash_method":"MD5 of lexically sorted CONFIG_* entries with values y or m, joined by LF and terminated by LF."
    }
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))
    print(f"Detailed reports: {out.resolve()}")
if __name__ == "__main__":
    main()
