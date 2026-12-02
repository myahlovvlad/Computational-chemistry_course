from pathlib import Path
import hashlib
import json
import argparse

def reproduce(root, cid):
    path = root / "data/compounds.json"
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    records = json.loads(raw.decode("utf-8"))
    selected = [record for record in records if record["cid"] == cid]
    if len(selected) != 1:
        raise ValueError("Ожидалась одна запись")
    spaced = raw + b" "
    result = {
        "kind": "calculated",
        "input_sha256": digest,
        "selected_cid": selected[0]["cid"],
        "same_bytes_after_whitespace_change": raw == spaced,
        "same_sha256_after_whitespace_change": hashlib.sha256(spaced).hexdigest() == digest,
        "semantic_identity": json.loads(spaced.decode("utf-8")) == records,
        "source_unchanged": path.read_bytes() == raw,
        "chemical_identity": "NOT_ESTABLISHED_BY_FILE_HASH"
    }
    passed = (not result["same_bytes_after_whitespace_change"]
              and not result["same_sha256_after_whitespace_change"]
              and result["semantic_identity"] and result["source_unchanged"])
    result["control_status"] = "PASS" if passed else "FAIL"
    return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Контрольный опыт T08")
    parser.add_argument("--cid", type=int, default=5311037)
    args = parser.parse_args()
    ROOT = Path(__file__).resolve().parents[1]
    print(json.dumps(reproduce(ROOT, args.cid), ensure_ascii=False, indent=2, allow_nan=False))
