import json
import re
from collections import Counter

paths, ips, statuses, total = Counter(), set(), Counter(), 0

with open("/app/access.log") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        total += 1
        ips.add(line.split()[0])
        m = re.search(r'"(?:GET|POST|PUT|DELETE|HEAD|PATCH) (\S+) \S+" (\d{3})', line)
        if m:
            paths[m.group(1)] += 1
            statuses[m.group(2)] += 1

max_count = max(paths.values())
top_path = sorted(p for p, c in paths.items() if c == max_count)[0]

with open("/app/report.json", "w") as out:
    json.dump(
        {
            "total_requests": total,
            "unique_ips": len(ips),
            "status_counts": dict(statuses),
            "top_path": top_path,
        },
        out,
    )
print("wrote /app/report.json")
