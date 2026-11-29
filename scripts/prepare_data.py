import json, re, sys
import pandas as pd

TRAIN = "train_raw.jsonl"            # or train_raw_1.jsonl (identical)
XLSX  = "data_starter.xlsx"
TEST  = "test_raw.jsonl"
SYS   = "system_prompt.txt"
OUT   = (sys.argv[1] if len(sys.argv) > 1 else ".") + "/train_formatted.jsonl"

CATS = {"delivery","refund_return","product_fault","payment_billing","account_access","general_enquiry"}
URGS = {"low","medium","high"}

system = open(SYS, encoding="utf-8").read().strip()

rows = []
for l in open(TRAIN, encoding="utf-8"):
    if l.strip():
        r = json.loads(l); r["src"] = "train"; rows.append(r)

df = pd.read_excel(XLSX, sheet_name="data_starter", dtype=str)
for r in df.to_dict("records"):
    rows.append({"id": r["id"].strip(), "message": r["message"], "category": r["category"],
                 "urgency": r["urgency"], "needs_human": r["needs_human"], "src": "xlsx"})

def clean(s): return re.sub(r"\s+", " ", str(s)).strip()
norm = lambda s: re.sub(r"\W+", " ", s.lower()).strip()

out, seen, flipped = [], set(), []
for r in rows:
    msg, cat, urg = clean(r["message"]), clean(r["category"]).lower(), clean(r["urgency"]).lower()
    assert cat in CATS and urg in URGS, f"bad label {r['id']}: {cat}/{urg}"
    orig = r["needs_human"]
    orig = orig if isinstance(orig, bool) else str(orig).strip().upper() == "TRUE"
    nh = (urg == "high")                       # standardised rule
    if nh != orig: flipped.append((r["id"], urg, orig, nh, msg))
    k = norm(msg)
    assert k not in seen, f"duplicate message {r['id']}"
    seen.add(k)
    out.append({"system": system, "user": msg,
                "assistant": json.dumps({"category": cat, "urgency": urg, "needs_human": nh},
                                        separators=(",", ":"))})

test = {norm(json.loads(l)["message"]) for l in open(TEST, encoding="utf-8") if l.strip()}
assert not (seen & test), "train/test overlap!"

with open(OUT, "w", encoding="utf-8") as f:
    for o in out: f.write(json.dumps(o, ensure_ascii=False) + "\n")

print(f"wrote {len(out)} rows to {OUT}")
print(f"needs_human changed on {len(flipped)} rows (medium true -> false)")
for x in flipped: print("  ", x[0], x[4][:90])