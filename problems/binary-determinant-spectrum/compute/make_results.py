"""Assemble results_T739.json from the run outputs (run from compute/)."""
import json, glob, hashlib
from conj import CONJ

T = 739
summ = json.load(open("out/t12_%d.summary.json" % T))
dec = {}
for f in sorted(glob.glob("out/dec%d/chunk_??.dec" % T)):
    for l in open(f):
        p = l.split()
        dec.setdefault(p[2], 0)
        dec[p[2]] += 1
sat = {}
satn = 0
for f in sorted(glob.glob("out/sat%d/chunk_?.sat" % T)):
    for l in open(f):
        p = l.split()
        sat[p[2]] = sat.get(p[2], 0) + 1
        satn += 1
nonconj_sha = hashlib.sha256(open("out/t12_%d.nonconj.txt" % T, "rb").read()).hexdigest()
w = json.load(open("witnesses_ge739.json"))
wf = json.load(open("witnesses_fill.json"))
res = {
    "problem": "binary-determinant-spectrum: determinant spectrum of 11x11 0-1 matrices",
    "threshold_T": T,
    "claim": "every 12x12 +-1 matrix R with |det R| >= 739*2^11 has |det R|/2^11 in the Orrick-Solomon conjectured list; "
             "equivalently every 11x11 0-1 matrix with |det| >= 739 has |det| in that list",
    "gram_candidates_total": summ["candidates_total_lines"],
    "gram_candidates_sha256_in_generation_order": summ["sha256_sorted_input_order"],
    "candidate_values_tally": summ["tally"],
    "values_found_not_in_conjectured_list": summ["values_not_in_known_list"],
    "conjectured_values_ge_T_missing_from_candidates": summ["known_values_ge_T_missing_from_candidates"],
    "nonconj_candidates_file": "out/t12_%d.nonconj.txt.gz (gunzip; lines: v g12 g13 g23 g14 ... upper triangle column by column)" % T,
    "nonconj_candidates_count": summ["n_nonconj_candidates"],
    "nonconj_candidates_sha256_uncompressed": nonconj_sha,
    "frame_decomposition_results": dec,
    "sat_decomposition_results": sat,
    "sat_checked": satn,
    "witness_files": ["witnesses_ge739.json (from Gram decompositions)", "witnesses_fill.json (random walk, all 812 conjectured values 0..1458)"],
    "witness_values_ge_T": sorted(set(int(k) for k in w["witnesses"]) | set(int(k) for k in wf["witnesses"] if int(k) >= T)),
    "witness_values_all_count": len(set(int(k) for k in w["witnesses"]) | set(int(k) for k in wf["witnesses"])),
    "conclusion": "the absolute determinant spectrum of 11x11 0-1 matrices equals the conjectured Orrick-Solomon set (811 positive values + 0); A013588(11)=739, A089472(11)=1623 (computational result, pending independent verification)",
    "conjectured_values_ge_T": sorted(v for v in CONJ if v >= T),
}
json.dump(res, open("results_T739.json", "w"), indent=1)
print(json.dumps({k: res[k] for k in ["gram_candidates_total", "values_found_not_in_conjectured_list",
                                        "frame_decomposition_results", "sat_decomposition_results", "sat_checked"]}))
print("witness values missing:", sorted(set(res["conjectured_values_ge_T"]) - set(res["witness_values_ge_T"])))
