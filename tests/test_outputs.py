import json
import re
from collections import Counter
from pathlib import Path

LOG_PATH = Path("/app/access.log")
REPORT_PATH = Path("/app/report.json")

LOG_RE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) \S+" '
    r'(?P<status>\d{3}) (?P<size>\S+)'
)


def _parse_log():
    ips, paths, statuses = [], [], []
    for line in LOG_PATH.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        m = LOG_RE.match(line)
        assert m, f"unparseable log line, fixture is broken: {line!r}"
        ips.append(m.group("ip"))
        paths.append(m.group("path"))
        statuses.append(m.group("status"))
    return ips, paths, statuses


def _load_report():
    assert REPORT_PATH.exists(), "no report.json found at /app/report.json"
    text = REPORT_PATH.read_text()
    assert text.strip(), "report.json is empty"
    return json.loads(text)


def test_total_requests():
    """instruction.md criterion 1: report['total_requests'] equals the number of log lines."""
    ips, _, _ = _parse_log()
    report = _load_report()
    assert report.get("total_requests") == len(ips)


def test_unique_ips():
    """instruction.md criterion 2: report['unique_ips'] equals the count of distinct client IPs."""
    ips, _, _ = _parse_log()
    report = _load_report()
    assert report.get("unique_ips") == len(set(ips))


def test_status_counts():
    """instruction.md criterion 3: report['status_counts'] maps each HTTP status code (as a string) to its count."""
    _, _, statuses = _parse_log()
    expected = dict(Counter(statuses))
    report = _load_report()
    assert report.get("status_counts") == expected


def test_top_path():
    """instruction.md criterion 4: report['top_path'] is the most-requested path, ties broken alphabetically."""
    _, paths, _ = _parse_log()
    counts = Counter(paths)
    max_count = max(counts.values())
    expected_top = sorted(p for p, c in counts.items() if c == max_count)[0]
    report = _load_report()
    assert report.get("top_path") == expected_top
