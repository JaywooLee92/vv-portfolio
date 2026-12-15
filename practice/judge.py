"""제동 시험 로그 자동 판정기 (직접 완성하는 뼈대).

목표 사용법:
    python judge.py logs/            # 폴더 안 모든 .log 판정
    python judge.py logs/run_04.log  # 파일 하나 판정

각 함수의 TODO를 하나씩 채우고, test_judge.py에 테스트를 추가하세요.
AI에게 코드를 받아 붙여 넣지 말고, 막히면 '힌트만' 달라고 하세요.
"""

import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass
class Sample:
    time: datetime
    level: str            # "INFO" 또는 "ERROR"
    fields: dict          # 예: {"speed_kph": 59.98, "brake_req": 1, ...}


def parse_line(line):
    """로그 한 줄을 Sample로 바꾼다. 형식이 깨졌으면 None을 돌려준다.

    TODO (1주차 과제, 공부법 5~6주):
      - 공백으로 나누기: 시각, [레벨], 모듈, key=value ...
      - 시각은 datetime.strptime(..., "%Y-%m-%dT%H:%M:%S.%f")
      - key=value 는 숫자로 바꿀 수 있으면 float로
      - 어느 단계에서든 실패하면 None
    """
    raise NotImplementedError


def load_log(path):
    """파일을 읽어 (samples, bad_lines) 를 돌려준다.

    samples: 정상 파싱된 Sample 목록
    bad_lines: 파싱에 실패한 줄 번호 목록
    """
    raise NotImplementedError


def check_req01(samples):
    """제동 응답: 요청 후 300ms 이내 decel >= 2.0.

    돌려줄 값: "PASS", "FAIL", "NOT_TESTED"(제동 요청 없음) 중 하나
    """
    raise NotImplementedError


def check_req02(samples):
    """ERROR 줄 없음. "PASS" 또는 "FAIL"."""
    raise NotImplementedError


def check_req03(samples):
    """이웃 샘플 간격 50ms 이하. "PASS" 또는 "FAIL".

    힌트: ERROR 줄은 같은 시각에 찍히니 INFO 줄끼리만 비교하는 게 맞을까?
    """
    raise NotImplementedError


def check_req04(samples):
    """speed_kph >= 0. "PASS" 또는 "FAIL"."""
    raise NotImplementedError


def judge_file(path):
    """파일 하나를 판정해 (verdict, failed_reqs) 를 돌려준다.

    verdict: "PASS" / "FAIL" / "INCONCLUSIVE"
    failed_reqs: ["REQ-01", "REQ-05"] 처럼 실패한 ID 목록 (정렬)
    REQUIREMENTS.md 의 '최종 판정 규칙'을 따르세요.
    """
    raise NotImplementedError


def main(argv):
    # TODO: 폴더면 *.log 전부, 파일이면 하나만 판정해서
    #       "run_01.log  PASS" 형식으로 출력
    raise NotImplementedError


if __name__ == "__main__":
    main(sys.argv[1:])
