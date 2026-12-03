# Fintech platform: on-prem infrastructure case study

<p align="center"><img src="docs/architecture.png" alt="Architecture: Cloudflare and OpenVPN at the edge, a NAT/DMZ segment with MikroTik, nginx and audited SSH/RDP proxies, an internal network with production, dev/stage mirrors, GitLab, Vault, MinIO and an observability stack, all on a 4-node VMware vSphere cluster" width="100%"></p>

A sanitized write-up of the infrastructure I built and ran as the DevOps engineer of a fintech and crypto
payments company (Jun 2024 – Jul 2026, under NDA). The company and its infrastructure no longer exist.
Names, hostnames and addresses are removed. The text is my own summary of the knowledge-transfer document
I wrote when I handed the platform over.

**My role:** built the platform from scratch, then led DevOps for a team of 15–20 developers
and mentored a junior DevOps engineer.

## Results

- 25+ microservices moved into a controlled environment, with prod, stage and dev on one private cloud.
- Fully automated CI/CD on self-hosted GitLab. No manual releases, and developers had no direct access to production.
- A weekly release train per project: changes verified on dev, then stage, then prod.
- Secrets moved into HashiCorp Vault, with a separate policy for every service.
- The platform was prepared for PCI DSS certification.

## Architecture

### Compute: VMware vSphere

- A 4-host ESXi cluster managed by vCenter, with HA and vMotion for fault tolerance.
- Host management traffic runs on its own network. No application VMs are attached to it.

### Network segments and access

| Segment | Purpose | What lives there |
|---|---|---|
| Management | ESXi and vCenter traffic only | hypervisor hosts |
| NAT / DMZ | the only way in or out, all traffic NATed | MikroTik, nginx edge proxy, SSH proxy, RDP proxy |
| Internal VM network | application and platform services | production, dev/stage, GitLab, Vault, MinIO, monitoring |
| VPN clients | remote engineers | no VMs |
| Office | office users | no VMs |

- **MikroTik** is the router, firewall and VPN endpoint. Its rules allow no direct inbound route to the internal network.
- **nginx** terminates TLS, balances customer traffic to the frontend and backend, and puts an authentication gate in front of dev and stage.
- **SSH and RDP proxies** are the single gateways for administrator sessions. Every session is logged and shipped to Loki for audit.
- Remote access requires the **VPN**. Sensitive services were also limited to registered devices.

### Production

- **Backend API:** core business logic and transaction processing. Secrets are injected from Vault, and transaction success and failure rates are tracked from its logs.
- **Frontend:** the customer web app behind nginx.
- **PostgreSQL:** a primary for reads and writes plus a synchronous replica for failover and DR. Replication lag is checked regularly.
- **Redis:** sessions, caching and queues. Hit ratio and memory usage are monitored.

### Dev and stage

Dev and stage are full-stack mirrors of production, each with its own backend, frontend, PostgreSQL and Redis.
Stage is used for QA and UAT before a release. VM snapshots are allowed only for short-lived rollbacks and debugging,
never as backups.

### Platform services

- **GitLab:** source control and CI/CD.
  - Merges to production branches need an approved merge request.
  - Runners run on the target hosts with least-privilege permissions, so nothing outside the network can deploy.
- **Vault:** API keys, database credentials and external tokens, with an HCL policy per service.
  - Tokens for each environment were rotated monthly.
- **MinIO:** S3-compatible storage for backups and static files.
  - Its interface matches S3, which made the later move to AWS straightforward.
- **Portainer:** lets developers start temporary containers and test services quickly.

### Backups

| Data | Method |
|---|---|
| Primary database VM | full-VM backups with Veeam |
| Application data | `pg_dump` jobs in GitLab pipelines, with checks that the dumps can be restored |
| Dev/stage VMs | short-lived vSphere snapshots only |

### Observability

- **Prometheus, Loki and Grafana:** node_exporter and promtail on every VM.
  - A separate Prometheus scrapes nginx for request rate, errors and latency.
- **Access monitoring:** login attempts and admin sessions on critical nodes.
- **Change tracking:** commits, Vault changes and infrastructure changes can be correlated with metrics and logs.
- **External signals:** Cloudflare for CDN, WAF and security alerts, Grafana Cloud for access analytics by country, and Uptime Kuma as an independent uptime check.

## Later: new products on AWS (2025–2026)

- Production for each new product ran in its **own AWS account**, isolated from the others (EC2, VPC, Secrets Manager, RDS or self-managed PostgreSQL).
- I wrote the IAM policies myself.
- The vSphere cluster stayed as dev and stage, with tools chosen to match AWS (MinIO in dev, S3 in prod).
- On-prem and AWS were connected by a MikroTik tunnel, Teleport and GitLab runners.
- Security moved towards Zero Trust: Teleport for access, OPA policies, Trivy and Snyk scans in CI/CD, RBAC.

## Trade-offs and what I would change

- **Manual secret rotation.** Monthly manual rotation of Vault tokens worked, but it depends on people remembering to do it. I would switch to dynamic database credentials and short-lived tokens that renew automatically.
- **Device and password-based access.** Limiting access to registered devices and putting basic auth in front of dev and stage are weak controls. Identity-aware access with SSO and short-lived certificates is better. This is why Teleport came later.
- **One observability VM.** Metrics and logs for every environment lived on a single VM, which made it a single point of failure for audits. I would run a dedicated, redundant monitoring stack with explicit retention, and ship audit logs to storage that cannot be modified.
- **Runners on target hosts.** Runners on the target hosts kept deployments internal, but a compromised pipeline could act on a production host. I would use ephemeral runners and a pull-based deployment model.
- **Hand-built VMs.** Infrastructure as code (Terraform for vSphere and AWS, Ansible for hosts) would have made the platform easier to rebuild and review.

## Repository contents

| Path | What it is |
|---|---|
| `docs/architecture.png` | the diagram above |
| `docs/architecture.svg` | the same diagram as SVG |
| `docs/gen.py` | script that generates the SVG (icons from [homarr-labs/dashboard-icons](https://github.com/homarr-labs/dashboard-icons)) |

No configuration from the real system is published here.

## License

Text and diagram: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Script: MIT.
