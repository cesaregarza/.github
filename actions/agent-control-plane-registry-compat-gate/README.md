# Agent Control Plane Registry Compatibility Gate

Reusable gate for deployment repositories that mount a generated
agent-control-plane registry overlay. It reads the deployment-pinned
`agent-platform` revision, fetches a broker-scoped read token, checks out that
exact revision, and runs the repo-local compatibility validator against the
pull request config.

## Usage

```yaml
jobs:
  agent-control-plane-deployed-registry-compat:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write
    steps:
      - uses: actions/checkout@v4
      - uses: cesaregarza/.github/actions/agent-control-plane-registry-compat-gate@<pinned-sha>
```

Consumers must pin the action to an immutable commit SHA or signed release tag.
Do not use `@main`.

## Threat Model

This protects against merging deployment registry overlays that are incompatible
with the actually deployed Mandate control-plane revision. The deployment repo
still owns the pin and the overlay; the action only materializes the deployed
source and runs the repo-local validator.

It does not grant dispatch, import manifests, approve capabilities, deploy the
control plane, or decide whether an overlay is operationally desirable. A
passing compatibility check is only one required input to the normal review,
policy, admission, lease, broker, and output-gate paths.

The action must never receive repository secrets, provider credentials,
database credentials, deployment tokens, or raw vault access as inputs. It uses
GitHub OIDC to request only the `mandate-contracts-read` capability from the
credential broker. The consuming job must grant `id-token: write` and should
grant only `contents: read` otherwise.

Branch protection must make this check required on protected deployment
branches. A passing optional check is observability, not a deployment gate.
