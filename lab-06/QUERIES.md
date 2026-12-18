# Lab 06 - PromQL Queries and Observability

Student: `yelizarovaliza`

The following queries use metrics scraped from the integration and production environments.

All queries are filtered by the student label to isolate this project's metrics.

## 1. Error rate by environment

**Question:** What is the application error rate in integration and production?

```promql
sum by (env) (
  rate(app_errors_total{student="yelizarovaliza"}[5m])
)
```

**Explanation:**  
Calculates the per-second rate of application errors over the last five minutes, grouped by environment. This helps compare application error rates between integration and production.

**Observed result:**

```
integration: 0
prod: 0
```

The observed error rate was 0 in both environments during the
five-minute query window.

Although controlled HTTP 500 responses were generated through
the `/fail` endpoint in both environments, those requests were
not necessarily within the five-minute observation window when
the query was executed.

![screenshoot](image.png)

## 2. 95th percentile request latency by environment

**Question:** What is the p95 request latency in integration and production?

```promql
histogram_quantile(
  0.95,
  sum by (le, env) (
    rate(app_request_seconds_bucket{student="yelizarovaliza"}[5m])
  )
)
```

**Explanation:**  
Calculates the 95th percentile of request duration using histogram buckets. The result is expressed in seconds and grouped by environment.

**Observed result:**

```
"integration" 0.00475
prod: 0.004750000000000001
```

![screen](image-1.png)

## 3. Request throughput comparison

**Question:** Which environment handles more requests per second?

```promql
sum by (env) (
  rate(app_requests_total{student="yelizarovaliza"}[5m])
)
```

**Explanation:**  
Calculates the total number of application requests per second over the last five minutes, grouped by environment. This allows comparison of request throughput between integration and production.

**Observed result:**

```
"integration" 0.15
prod: 0.21666666666666667
```

Production handled more requests per second during the observed
five-minute window

![screen](image-2.png)

## Notes

- Queries aggregate metrics across application replicas using `sum by (env)`.
- The `student` label isolates this project's metrics.
- The platform adds the `student`, `env`, and `copy` labels.
- VictoriaMetrics scrapes targets every 30 seconds.
- Rate queries use a rolling five-minute window and require sufficient
  scraped samples to calculate meaningful results.
- Request IDs are included in structured application logs and are not
  used as Prometheus labels.
