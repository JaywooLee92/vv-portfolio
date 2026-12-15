"""judge.py 테스트. 예시 2개만 들어 있어요. 나머지는 직접 추가하세요.

실행: python -m pytest -v
"""

import pytest

from judge import parse_line


def test_parse_line_normal():
    s = parse_line("2026-12-14T09:00:01.150 [INFO] BRK "
                   "speed_kph=59.98 brake_req=1 decel_mps2=3.00")
    assert s is not None
    assert s.level == "INFO"
    assert s.fields["speed_kph"] == pytest.approx(59.98)
    assert s.fields["brake_req"] == 1


def test_parse_line_truncated_returns_none():
    assert parse_line("2026-12-14T09:00:01.150 [INFO] BRK speed_k") is None


# TODO 아이디어 (공부법 8~10주차):
# - 빈 줄, 공백만 있는 줄
# - 시각 형식이 틀린 줄
# - ERROR 줄 파싱
# - check_req01: 응답 290ms(PASS) / 300ms(PASS) / 310ms(FAIL) 를 parametrize로
# - check_req01: 감속도 1.99(FAIL) / 2.00(PASS)
# - check_req03: 간격 50ms(PASS) / 60ms(FAIL)
# - judge_file: tmp_path에 작은 로그를 직접 써서 판정
# - 최종: logs/answer_key.csv 와 judge_file 결과가 전부 같은지 확인하는 테스트
