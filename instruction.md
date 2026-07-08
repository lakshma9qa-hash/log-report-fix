# Log Report

You are given an Apache-style access log at `/app/access.log`, in Combined Log Format
(e.g. `127.0.0.1 - - [10/Oct/2023:13:55:36 +0000] "GET /index.html HTTP/1.1" 200 1024`).

Parse the log and write a JSON summary to `/app/report.json` with exactly these fields:

1. `total_requests` — integer, the total number of log lines.
2. `unique_ips` — integer, the number of distinct client IP addresses.
3. `status_counts` — object mapping each HTTP status code, as a string (e.g. `"200"`), to
   the number of requests with that status.
4. `top_path` — string, the request path (e.g. `/index.html`) with the most requests.
   If multiple paths are tied for the most requests, use the one that comes first
   alphabetically.

Example output shape:

```json
{
  "total_requests": 42,
  "unique_ips": 7,
  "status_counts": {"200": 38, "404": 4},
  "top_path": "/index.html"
}
```

Save the file at exactly `/app/report.json`.
