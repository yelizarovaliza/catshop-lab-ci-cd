# Lab 05 — Promotion record

## 1. Application image

- Repository: `ghcr.io/yelizarovaliza/catshop-lab-ci-cd`
- Git commit: `3613194632fec8f6883f6fc081f5a24e79044749`
- Image digest: `sha256:42f7af6c49a99bf8c8bf40ca1e980e960aaf5f2a636f1769807e8894dfe2fd92`
- Immutable image reference: `ghcr.io/yelizarovaliza/catshop-lab-ci-cd@sha256:42f7af6c49a99bf8c8bf40ca1e980e960aaf5f2a636f1769807e8894dfe2fd92`

The image was built once and the resolved digest was used for the integration deployment. The production deployment is still pending.

## 2. Environments

| Environment | URL                                             | Deployment status                   |
| ----------- | ----------------------------------------------- | ----------------------------------- |
| Integration | https://grizik.tech/yelizarovaliza/integration/ | Successful — readiness check passed |
| Production  | https://grizik.tech/yelizarovaliza/prod/        | Pending deployment to `main`        |

## 3. Deployment workflow

- Workflow: [Lab 05 — Build and promote](../.github/workflows/lab-05.yml)
- Successful integration deployment: [Run #15](https://github.com/yelizarovaliza/catshop-lab-ci-cd/actions/runs/49929452487)
- Pull request validation attempt: [Run #16](https://github.com/yelizarovaliza/catshop-lab-ci-cd/actions/runs/49929461355)

Deployment order:

1. Build and push the Docker image to GHCR.
2. Resolve the immutable image digest.
3. Deploy the edge proxy.
4. Deploy the integration environment and verify readiness.
5. Deploy production from `main` after environment approval.

The successful push run built the image, resolved the digest above, deployed the edge and integration environment, and passed the integration readiness check. Production was correctly skipped because this run was from the feature branch.

The separate pull request run did not apply infrastructure. It stopped while obtaining the deployment certificate because `grizik.tech:443` was unreachable from the runner. This was an infrastructure connectivity failure, not a Terraform plan or apply failure.

## 4. Production protection

- GitHub Environment: `prod`
- Required reviewer: enabled
- Deployment branch restriction: `main`
- Production deployment from pull requests: disabled
- Production deployment from feature branches: disabled
- Production deployment: pending; no successful production deployment is recorded yet.

## 5. Rollback

A separate manual workflow is available:

[Lab 05 — Production rollback](../.github/workflows/lab-05-rollback.yml)

It accepts a previous immutable image digest and its source Git commit SHA, then plans and applies that image to production behind the `prod` Environment protection rule.

- Rollback workflow run: not run yet.
- Rollback tested: No — workflow is implemented but has not yet been validated against a deployed production environment.

## 6. Verification

- Integration readiness endpoint: https://grizik.tech/yelizarovaliza/integration/ready
- Production readiness endpoint: https://grizik.tech/yelizarovaliza/prod/ready
- Integration deployment verified by Actions: Yes — Run #15 passed.
- Production deployment verified: No — pending deployment to `main`.
- Rollback tested: No.

## 7. Architecture notes

Integration and production use separate Terraform states, Docker networks, and PostgreSQL containers. They share the course Docker host and deployment pipeline, but use environment-specific configuration and secrets. The edge stack owns the single published entry point and routes traffic to the two environments.
