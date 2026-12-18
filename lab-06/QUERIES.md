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
{"env":"integration" 0.00475	}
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
{"env":"integration" 0.06666666666666667}
```

![screen](image-2.png)

## Notes

- Queries aggregate across application replicas using `sum by (env)`.
- The `student` label isolates this project's metrics.
- The platform adds the `student`, `env`, and `copy` labels.
- VictoriaMetrics scrapes targets every 30 seconds. Results may take up to approximately one minute to become available after deployment.
- Request IDs are included in structured application logs, not used as Prometheus labels.
