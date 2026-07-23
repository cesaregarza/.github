# Agent Workloads Identity Digest Drift Gate

Reusable gate for deployment repositories that pin `agent-workloads` release
artifacts. It fetches the scoped SOPS drift-gate key from the credential broker,
decrypts only the workload identity token secret, and runs the repo-local check
that compares token `code_digest` claims to deployed release pins.

## Usage

```yaml
jobs:
  agent-workloads-identity-digest-drift:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write
    steps:
      - uses: actions/checkout@v4
      - uses: cesaregarza/.github/actions/agent-workloads-identity-digest-drift-gate@<pinned-sha>
```

Consumers must pin the action to an immutable commit SHA or signed release tag.
Do not use `@main`.

## Threat Model

This protects against a deployment config that updates workload image or
manifest pins without re-minting the matching workload identity tokens. The
brokered Age key is scoped to the workload identity token secret and is exposed
only to this job.

It does not mint tokens, decide which workload digest is correct, approve a
deployment, grant dispatch, or validate runtime behavior. The deployment
repository still owns its release pins, SOPS policy, branch protection, and
required-check configuration.

The action must never receive repository secrets, workload identity HMAC seeds,
provider credentials, database credentials, or raw SOPS keys as inputs. It uses
GitHub OIDC to request only the `sops-drift-gate-decrypt` capability from the
credential broker. The consuming job must grant `id-token: write` and should
grant only `contents: read` otherwise.

Branch protection must make this check required on protected deployment
branches. A passing optional check is observability, not a deployment gate.
