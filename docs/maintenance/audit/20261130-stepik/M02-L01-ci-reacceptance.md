# M02-L01 — CI reacceptance, 2026-12-02

Evidence commit: bed59c02c0dafff35c8ebeaedc6c6ea37c814ddc.
GitHub Actions run: https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679

Snapshot of observed job steps, not a claim that the full workflow is complete. Earlier cross-audit captures pre-CI state.

| Job | Step | Status | Conclusion |
|---|---|---|---|
| [pilot (ubuntu-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548071) | M02-L01 offline publication and handoff regression | completed | success |
| [pilot (ubuntu-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548071) | Build M02-L01 offline publication archives | completed | success |
| [pilot (ubuntu-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548071) | Run python scripts/check_les_audit.py | completed | success |
| [pilot (ubuntu-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548071) | Run uv run --project scripts/environment --frozen --group chem python scripts/validate_course.py --out tmp/ci-structure.json | completed | success |
| [pilot (ubuntu-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548071) | Run uv run --project scripts/environment --frozen --group chem python scripts/run_course.py --out tmp/ci-course | in_progress | — |
| [pilot (ubuntu-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548071) | Run uv run --project scripts/environment --frozen --group chem python scripts/run_instructor_references.py --out tmp/ci-references | pending | — |
| [pilot (ubuntu-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548071) | Run uv run --project scripts/environment --frozen --group chem python parser/validate_package.py parser/dist/ci | pending | — |
| [pilot (windows-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548635) | M02-L01 offline publication and handoff regression | completed | success |
| [pilot (windows-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548635) | Build M02-L01 offline publication archives | completed | success |
| [pilot (windows-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548635) | Run python scripts/check_les_audit.py | completed | success |
| [pilot (windows-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548635) | Run uv run --project scripts/environment --frozen --group chem python scripts/validate_course.py --out tmp/ci-structure.json | completed | success |
| [pilot (windows-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548635) | Run uv run --project scripts/environment --frozen --group chem python scripts/run_course.py --out tmp/ci-course | pending | — |
| [pilot (windows-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548635) | Run uv run --project scripts/environment --frozen --group chem python scripts/run_instructor_references.py --out tmp/ci-references | pending | — |
| [pilot (windows-latest)](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/job/143312548635) | Run uv run --project scripts/environment --frozen --group chem python parser/validate_package.py parser/dist/ci | pending | — |

The M02-L01 regression step runs the three unittest cases: source/platform map, learner/teacher ZIP generation and ZIP integrity with separated keys, real T07 Python blocks plus handoff build/review in temporary checkout and negative tamper/extra/missing-file tests. Successful step is evidence for these checks, not for every learner Notebook, browser, independent scientific review or live Stepik. Python 3.12 CI profile; Windows runner is not a WSL installation test.

## Generated learner artifacts

- [m02-l01-learner-publication-windows-latest](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/artifacts/15583705248) (228428 bytes, expired=false).
- [m02-l01-learner-publication-ubuntu-latest](https://github.com/myahlovvlad/Computational-chemistry_course/actions/runs/46838428679/artifacts/15583665325) (227423 bytes, expired=false).

Teacher archive is built and tested separately but deliberately not published in the learner artifact. Build locally using `python parser/build_m02_l01_manual.py --out tmp/m02-l01-manual`.

G3: M02-L01 targeted regression PASS for successful job steps above. G4: manual archives built where build step succeeded; live Stepik and HTML/browser acceptance NOT_RUN. G5 NOT_RUN. Full workflow conclusion not yet established. Public release remains blocked pending platform and pilot/review gates.
