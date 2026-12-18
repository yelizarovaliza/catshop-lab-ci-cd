# Production Promotion

## Deployment Overview

The application was successfully deployed to both Integration and Production environments through the GitHub Actions workflow.

**Successful workflow run:** [Lab 05 deployment – run #50391363701](https://github.com/yelizarovaliza/catshop-lab-ci-cd/actions/runs/50391363701)

- **Branch:** `lab-06`
- **Commit:** `a0ee668070345a1a02d4b10c297b77932e31e30c`
- **Result:** Successful

The `lab-06` branch was temporarily allowed to trigger the Production deployment to validate the complete deployment pipeline before restoring the final production branch restrictions.

## Promotion Process

The deployment pipeline follows this sequence:

1. Build the application Docker image.
2. Push the image to GitHub Container Registry (GHCR).
3. Resolve the immutable image digest.
4. Deploy the image to the Edge environment.
5. Deploy the same image digest to Integration.
6. Run Integration QA checks.
7. Deploy the same image digest to Production after the deployment gate.
8. Verify Terraform convergence for all environments.

## Immutable Artifact

The same Docker image digest was used in both Integration and Production:

```text
sha256:f9d1ea9f975876133d159528b527063468186a0b998b9ccf4b8f81677b17fbef
```

This ensures that Production runs the exact artifact that was tested in Integration.

## Environment Verification

Both environments passed their readiness checks.

| Check                | Integration               | Production               |
| -------------------- | ------------------------- | ------------------------ |
| Readiness            | `true`                    | `true`                   |
| Storage              | PostgreSQL                | PostgreSQL               |
| Configuration hash   | `67ead8388a6118ce`        | `334ed21b003bd3d1`       |
| Secret fingerprint   | `3702545ead63`            | `35166a6d6572`           |
| Database fingerprint | `1bdc9aeabd01`            | `fc6a11535f56`           |
| Greeting             | `Hello from Integration!` | `Hello from Production!` |

The different configuration hashes, secret fingerprints, and database fingerprints confirm that the environments use separate configuration, secrets, and databases.

## Integration QA

The Integration QA job completed successfully and verified:

- `/health` and `/ready` endpoints.
- Both application replicas through `/whoami`.
- The deployed image digest through `/version`.
- Visit counter functionality through `/visits`.
- Public access to internal replica metrics is denied with HTTP 403.

## Terraform Convergence

Terraform convergence checks completed successfully for all three infrastructure states:

- Edge
- Integration
- Production

Each check confirmed that Terraform reported no further infrastructure changes after deployment.

## Observability Verification

VictoriaMetrics successfully scraped all four application replicas.

| Environment | Replica 0 | Replica 1 |
| ----------- | --------- | --------- |
| Integration | `up`      | `up`      |
| Production  | `up`      | `up`      |

The targets were verified through the VictoriaMetrics targets API using the student label `yelizarovaliza`.

- Active targets for this project: 4
- Targets with `up` status: 4
- Dropped targets: 0

## Production Deployment Policy

The successful deployment from `lab-06` was a temporary validation step.

For the final configuration, Production deployment is restricted to the `main` branch. The GitHub Actions workflow and the GitHub Environment `prod` branch restrictions must both enforce this policy.

The Production environment should retain its required reviewer approval gate.

## Conclusion

The complete deployment pipeline was successfully validated from the `lab-06` branch.

The validation confirmed that:

- The same immutable Docker image was promoted to Integration and Production.
- Both environments are healthy and use separate configuration, secrets, and databases.
- Integration QA passed.
- Terraform convergence checks passed for Edge, Integration, and Production.
- All four application replicas are successfully scraped by VictoriaMetrics.

The temporary `lab-06` Production deployment allowance is intended to be removed after validation, restoring `main` as the only permitted Production deployment branch.
