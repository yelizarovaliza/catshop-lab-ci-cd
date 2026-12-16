# Lab 05 — Production rollback

## Purpose

The rollback workflow restores production to a previously deployed
application image without rebuilding it.

It uses the existing `lab-05-prod` Terraform state and the protected
GitHub Environment `prod`.

## How to perform a rollback

1. Open the GitHub Actions tab.
2. Select **Lab 05 - Production rollback**.
3. Select **Run workflow** on the `main` branch.
4. Enter the digest of the previously deployed image.
5. Enter the full Git commit SHA used to build that image.
6. Start the workflow.
7. Approve the deployment when GitHub requests production approval.
8. Check that the rollback workflow succeeds and `/prod/ready` responds.

## Where to find the values

- `rollback_digest`: the `sha256:...` digest recorded by the
  **Resolve image digest** job in the successful deployment run.
- `rollback_git_sha`: the full commit SHA associated with that deployment run.

Use the digest and commit SHA from the same successful deployment.

## Safety

- Rollback can run only from `main`.
- Production approval remains required.
- The workflow validates the digest and commit SHA formats.
- The existing production Terraform state is reused.
- The application image is not rebuilt.

This rollback changes the application image reference. It does not restore
database contents, previous secrets, or previous environment variables.
