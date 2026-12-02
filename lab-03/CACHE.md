# Cache Verification

## Dependency Cache

The CI workflow uses `actions/cache@v4` to cache pip dependencies.

- Cache path: `~/.cache/pip`
- Cache key includes the operating system, Python version and requirements file hash.
- Restore keys provide a fallback when the exact key is unavailable.

## Docker Layer Cache

The reusable workflow uses Docker Buildx with GitHub Actions cache.

- Cache source: `type=gha`
- Cache destination: `type=gha`
- Cache mode: `max`
- Cache scope: `catshop`

## Cold and Warm Runs

Cold CI run: [first run](https://github.com/yelizarovaliza/catshop-lab-ci-cd/actions/runs/46912599843) - 1m run

Warm CI run: [run with commit empty](https://github.com/yelizarovaliza/catshop-lab-ci-cd/actions/runs/46913106356) - 39s run
