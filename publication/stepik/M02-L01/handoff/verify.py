from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def fingerprint(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def verify(root):
    root = root.resolve()
    manifest = load(root / "package_manifest.json")
    expected = manifest["files"]
    required = {"README.md", "data/compounds.json", "code/reproduce.py",
                "code/verify.py", "metadata/input_manifest.json",
                "metadata/path_map.json", "environment/environment.json",
                "environment/uv.lock", "results/result.json", "acceptance.json"}
    if not required <= set(expected) or not any(p.startswith("evidence/") for p in expected):
        raise ValueError("Неполный реестр")
    actual = set()
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError("Символическая ссылка: " + str(path))
        if path.is_file():
            actual.add(path.relative_to(root).as_posix())
    if actual != set(expected) | {"package_manifest.json"}:
        raise ValueError("Состав файлов не соответствует реестру")
    checks = []
    for relative, value in expected.items():
        path = (root / relative).resolve()
        path.relative_to(root)
        checks.append({"file": relative, "valid": path.is_file() and fingerprint(path) == value})
    return checks

def review(root, run=False):
    report = {"package_integrity": "NOT_RUN", "environment_check": "NOT_RUN",
              "execution_status": "NOT_RUN", "result_comparison": "NOT_RUN",
              "deviations": [], "scientific_review": "NOT_RUN", "decision": "PENDING"}
    try:
        report["files"] = verify(root)
        report["package_integrity"] = "PASS" if all(c["valid"] for c in report["files"]) else "FAIL"
    except (OSError, ValueError, KeyError, TypeError) as exc:
        report["package_integrity"] = "FAIL"
        report["deviations"].append(str(exc))
    if report["package_integrity"] != "PASS":
        report["decision"] = "STOP"
        return report
    if not run:
        return report
    # --run only after inspecting trusted code; hashes alone do not ensure safety.
    report["environment_check"] = "PASS" if sys.version_info[:2] == (3, 12) else "FAIL"
    report["receiver_python"] = sys.version
    if report["environment_check"] != "PASS":
        report["deviations"].append("Требуется Python 3.12 для заявленного профиля")
        report["decision"] = "STOP"
        return report
    try:
        expected = load(root / "acceptance.json")
        author = load(root / "results/result.json")
        required = {"selected_cid", "input_sha256", "same_bytes_after_whitespace_change",
                    "same_sha256_after_whitespace_change", "semantic_identity",
                    "source_unchanged", "control_status"}
        if set(expected) != required:
            raise ValueError("Некорректный состав критериев")
        process = subprocess.run([sys.executable, str(root / "code/reproduce.py"),
                                  "--cid", str(expected["selected_cid"])],
                                 cwd=root, capture_output=True, text=True, encoding="utf-8",
                                 env=None, timeout=30, check=True)
        report["execution_status"] = "PASS"
        observed = json.loads(process.stdout)
        report["observed"] = observed
        report["deviations"] = [field for field, value in expected.items()
                                if observed.get(field) != value or author.get(field) != value]
        report["result_comparison"] = "FAIL" if report["deviations"] else "PASS"
        report["decision"] = "COMPUTATIONAL_CONTROL_ACCEPTED" if not report["deviations"] else "INVESTIGATE"
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        if report["execution_status"] != "PASS":
            report["execution_status"] = "FAIL"
        else:
            report["result_comparison"] = "FAIL"
        report["deviations"].append(str(exc))
        report["decision"] = "INVESTIGATE"
    return report

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Проверка T08; --run только после просмотра кода")
    p.add_argument("--run", action="store_true")
    args = p.parse_args()
    print(json.dumps(review(Path(__file__).resolve().parents[1], args.run),
                     ensure_ascii=False, indent=2, allow_nan=False))
