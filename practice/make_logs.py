"""실습용 '차량 제동 시험' 로그 생성기.

사용법:
    python make_logs.py                 # logs/ 에 고정 시나리오 12개 + answer_key.csv
    python make_logs.py --random 30     # 무작위 시나리오 30개 추가 (rand_XX.log)
    python make_logs.py --seed 7        # 무작위 시드 바꾸기

요구사항은 REQUIREMENTS.md 를 보세요.
이 파일은 '문제 출제기'예요. 판정기(judge.py)는 직접 만드세요.
"""

import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

BASE_TIME = datetime(2026, 12, 14, 9, 0, 0)
PERIOD_MS = 10
DURATION_MS = 4000
BRAKE_AT_MS = 1000


def ts(ms):
    t = BASE_TIME + timedelta(milliseconds=ms)
    return t.strftime("%Y-%m-%dT%H:%M:%S.") + f"{ms % 1000:03d}"


def build_run(rng, speed_kph=60.0, latency_ms=150, target_decel=3.0,
              brake=True, error_at=None, gap=None, negative_at=None,
              corrupt_at=None):
    """한 번의 제동 시험 로그 줄 목록을 만든다."""
    lines = []
    v = speed_kph / 3.6  # m/s
    gap_start, gap_len = gap if gap else (None, None)

    for ms in range(0, DURATION_MS + 1, PERIOD_MS):
        req = 1 if (brake and ms >= BRAKE_AT_MS) else 0
        decel = 0.0
        if req and ms >= BRAKE_AT_MS + latency_ms and v > 0:
            decel = target_decel
        v = max(0.0, v - decel * PERIOD_MS / 1000)
        speed = v * 3.6 + (rng.uniform(-0.05, 0.05) if v > 0 else 0.0)
        speed = max(0.0, speed)

        if gap_start is not None and gap_start < ms < gap_start + gap_len:
            continue  # 기록 누락 구간

        if negative_at is not None and ms == negative_at:
            speed = -3.2

        line = (f"{ts(ms)} [INFO] BRK speed_kph={speed:.2f} "
                f"brake_req={req} decel_mps2={decel:.2f}")
        if corrupt_at is not None and ms == corrupt_at:
            line = line[: len(line) // 2]  # 잘린 줄
        lines.append(line)

        if error_at is not None and ms == error_at:
            lines.append(f"{ts(ms)} [ERROR] BRK fault_code=0x5A1 "
                         f"msg=pressure_sensor_timeout")
    return lines


FIXED = [
    # (파일명, build_run 인자, 기대 판정, 실패 요구사항)
    ("run_01.log", dict(), "PASS", ""),
    ("run_02.log", dict(speed_kph=80.0, latency_ms=200), "PASS", ""),
    ("run_03.log", dict(latency_ms=300), "PASS", ""),
    ("run_04.log", dict(latency_ms=310), "FAIL", "REQ-01"),
    ("run_05.log", dict(target_decel=1.9), "FAIL", "REQ-01"),
    ("run_06.log", dict(error_at=2000), "FAIL", "REQ-02"),
    ("run_07.log", dict(gap=(1500, 120)), "FAIL", "REQ-03"),
    ("run_08.log", dict(gap=(1500, 50)), "PASS", ""),
    ("run_09.log", dict(negative_at=3500), "FAIL", "REQ-04"),
    ("run_10.log", dict(corrupt_at=2500), "FAIL", "REQ-05"),
    ("run_11.log", dict(brake=False), "INCONCLUSIVE", ""),
    ("run_12.log", dict(latency_ms=400, error_at=1800), "FAIL",
     "REQ-01;REQ-02"),
]


def random_case(rng):
    """무작위 결함을 섞은 시나리오와 기대 판정을 만든다."""
    kw = dict(speed_kph=round(rng.uniform(30, 100), 1),
              latency_ms=rng.choice([100, 150, 200, 250, 290, 300,
                                     310, 350, 500]),
              target_decel=rng.choice([1.5, 1.9, 2.0, 2.5, 3.0, 4.0]))
    if rng.random() < 0.2:
        kw["error_at"] = rng.randrange(1100, 3900, 10)
    if rng.random() < 0.2:
        kw["gap"] = (rng.randrange(500, 3000, 10),
                     rng.choice([30, 50, 60, 100, 200]))
    if rng.random() < 0.15:
        kw["negative_at"] = rng.randrange(1100, 3900, 10)
    if rng.random() < 0.15:
        kw["corrupt_at"] = rng.randrange(100, 3900, 10)
    if rng.random() < 0.1:
        kw["brake"] = False

    failed = []
    if kw.get("brake", True) and (kw["latency_ms"] > 300
                                  or kw["target_decel"] < 2.0):
        failed.append("REQ-01")
    if "error_at" in kw:
        failed.append("REQ-02")
    if "gap" in kw and kw["gap"][1] > 50:
        failed.append("REQ-03")
    if "negative_at" in kw:
        failed.append("REQ-04")
    if "corrupt_at" in kw:
        failed.append("REQ-05")

    if failed:
        verdict = "FAIL"
    elif not kw.get("brake", True):
        verdict = "INCONCLUSIVE"
    else:
        verdict = "PASS"
    return kw, verdict, ";".join(failed)


def fix_overlaps(kw):
    """결함끼리 같은 시각에 겹쳐 서로 지우지 않게 조정한다."""
    # 제동 시작~응답 구간은 누락/잘린 줄이 없게 해서 REQ-01 정답이 흔들리지 않게 한다.
    win_start = BRAKE_AT_MS - 2 * PERIOD_MS
    win_end = BRAKE_AT_MS + kw["latency_ms"] + 2 * PERIOD_MS
    if "gap" in kw:
        g0, glen = kw["gap"]
        if g0 < win_end and g0 + glen > win_start:
            kw["gap"] = (win_end, glen)
    if "corrupt_at" in kw and win_start <= kw["corrupt_at"] <= win_end:
        kw["corrupt_at"] = win_end + PERIOD_MS
    if "gap" in kw:
        g0, glen = kw["gap"]
        for key in ("error_at", "negative_at", "corrupt_at"):
            if key in kw and g0 < kw[key] < g0 + glen:
                kw[key] = g0 + glen
    if "negative_at" in kw and kw.get("corrupt_at") == kw["negative_at"]:
        kw["corrupt_at"] += PERIOD_MS
    return kw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="logs")
    ap.add_argument("--random", type=int, default=0)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []

    for name, kw, verdict, failed in FIXED:
        (out / name).write_text("\n".join(build_run(rng, **kw)) + "\n",
                                encoding="utf-8")
        rows.append((name, verdict, failed))

    for i in range(1, args.random + 1):
        kw, verdict, failed = random_case(rng)
        kw = fix_overlaps(kw)
        name = f"rand_{i:02d}.log"
        (out / name).write_text("\n".join(build_run(rng, **kw)) + "\n",
                                encoding="utf-8")
        rows.append((name, verdict, failed))

    with open(out / "answer_key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["file", "verdict", "failed_reqs"])
        w.writerows(rows)
    print(f"{len(rows)}개 로그와 answer_key.csv를 {out}/ 에 만들었어요.")


if __name__ == "__main__":
    main()
