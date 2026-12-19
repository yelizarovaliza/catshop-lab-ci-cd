# Lab 06 - PromQL Queries and Observability

Student: `yelizarovaliza`

The following queries use metrics scraped from the integration and production environments. All queries are filtered by the `student` label to isolate this project’s metrics.

## 1. Error rate by environment

**Question:** What is the application error rate in integration and production?

```promql
sum by (env) (
  rate(app_errors_total{student="yelizarovaliza"}[5m])
)
```

![alt text](image-3.png)

This query calculates the number of application errors per second over the last five minutes, grouped by environment.

## 2. Request latency (p95) by environment

**Question:** What is the 95th percentile of request latency in each environment?

```promql
histogram_quantile(
  0.95,
  sum by (env, le) (
    rate(http_request_duration_seconds_bucket{student="yelizarovaliza"}[5m])
  )
)
```

![alt text](image-4.png)

The query calculates p95 request latency from the histogram buckets and groups the results by environment. The result is expressed in seconds.

Because histogram quantiles are estimated from bucket boundaries, the result is an approximation rather than an exact measurement.

## 3. Request throughput by environment

**Question:** How many HTTP requests does each environment handle per second?

```promql
sum by (env) (
  rate(app_requests_total{student="yelizarovaliza"}[5m])
)
```

![alt text](image-7.png)

This query calculates the average HTTP request rate over the last five minutes, grouped by environment.

## 4. Prometheus scrape status

**Question:** Are all application replicas being scraped successfully?

```promql
up{student="yelizarovaliza"}
```

![alt text](image-5.png)

A value of `1` means that Prometheus successfully scraped the target. A value of `0` means that the scrape failed.

The expected result is four active targets: two integration replicas and two production replicas.

## 5. Scraped samples per target

**Question:** Is Prometheus collecting application metrics from all targets, rather than merely reporting that the targets are reachable?

```promql
scrape_samples_scraped{student="yelizarovaliza"}
```

![alt text](image-6.png)

This query shows how many samples Prometheus collected during the latest scrape of each target. A non-zero value confirms that the target exposed metrics that Prometheus could collect.

## 6. Results and observations

The queries above provide visibility into application errors, request latency, throughput, and Prometheus scraping health across integration and production.

- **Error rate:** compare the values for `integration` and `prod` to identify differences in application errors.
- **Request latency:** compare p95 values to identify differences in response time. Histogram-based quantiles are estimates and depend on the configured bucket boundaries.
- **Throughput:** compare request rates to understand the traffic handled by each environment.
- **Scrape status:** verify that all four targets report `up = 1`.
- **Scraped samples:** verify that each target reports a non-zero number of scraped samples.
