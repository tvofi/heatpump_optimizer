#!/usr/bin/env python3
"""RELEASE_NOTES.md v11.0.6: 'moved there automatically when the integration starts (config entry 1.2 to 1.3)'.

Metric: 1 when the version pair in the sentence differs from the config-entry version and minor version the release before and the release itself declare.
Key: CONFIG_ENTRY_VERSION and CONFIG_ENTRY_MINOR_VERSION in const.py at the two tags (git blobs), never the prose of another document.
Run: python3 -I dev/audit/rounds/round13/D6/s1/release_entry_version.py REPO RELEASE_NOTES.md [--perturb]
Expected 1; --perturb rewrites the pair in memory to the declared one and the count falls to 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; exact; cloud box B1, 4 cores.
"""
import os, re, subprocess, sys, time
t0, c0 = time.process_time(), time.thread_time()
repo, text = sys.argv[1], open(sys.argv[2]).read()


def version(tag):
    src = subprocess.run(["git", "-C", repo, "show", f"{tag}:custom_components/heatpump_optimizer/const.py"], capture_output=True, text=True, check=True).stdout
    return ".".join(re.search(rf"^{k}(?:: Final)?\s*=\s*(\d+)", src, re.M).group(1) for k in ("CONFIG_ENTRY_VERSION", "CONFIG_ENTRY_MINOR_VERSION"))


declared = version("v11.0.5"), version("v11.0.6")
if "--perturb" in sys.argv:
    text = text.replace("config entry 1.2 to 1.3", f"config entry {declared[0]} to {declared[1]}")
said = re.search(r"config entry ([\d.]+) to ([\d.]+)", text).groups()
print("sentence", said, "declared", declared)
print(f"RESULT entry_version_pairs_contradicted={int(said != declared)} count")
print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time() - c0, 1e-9):.2f} ratio")
print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")) + " count")
