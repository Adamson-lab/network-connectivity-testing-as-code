# Network Connectivity Testing as Code

Declarative Network Connectivity Testing as Code across AWS (`aws-reachability`), Azure (`azure-connectivity`), GCP (`gcp-network-intelligence`), and hybrid VPN/BGP (`hybrid-vpn-bgp`), featuring strict schema validation, positive reachability and negative deny assertions, RTT latency and packet-loss SLA evaluation, path MTU and TLS enforcement, JSON/CSV/JUnit XML/TXT reporting, SHA-256 audit ledger chaining, Terraform modules, OPA Rego policies, and implementations across 6 programming languages (Python, Go, Rust, TypeScript, PowerShell, and Bash).

Built and tested on Python 3.11+ (3.12 in container).

## 1. Executive summary

Ad-hoc manual ping, telnet, or curl checks cannot scale across multi-cloud VPCs/VNets, Kubernetes clusters, and hybrid WAN links, nor can they catch subtle security-group drift or latency/packet-loss SLA regressions before production impact. This repository implements a deterministic connectivity-as-code control plane (`nettestctl`) where every network path expectation is declared as YAML under `test-suites/*.yaml`, validated against JSON Schema and protocol/port/MTU bounds, evaluated for both positive allow and negative deny paths plus RTT and packet-loss SLAs, exported as provider JSONs, a unified CSV matrix, JUnit XML, and summary text, and chained into a tamper-evident SHA-256 ledger.

## 2. Business context

| Item | Statement |
| --- | --- |
| Problem | Manual, unrepeatable network connectivity checks and undetected firewall/route/SLA regressions across multi-cloud and hybrid paths |
| Stakeholders | Cloud & network engineers, platform/SRE teams, security/compliance engineers, CI/CD release owners |
| Drivers | Repeatable connectivity assertions in Git, explicit positive & negative reachability checks, RTT/packet-loss SLA enforcement, JUnit + SHA-256 auditability |
| Constraints | Full validation, evaluation, compilation, doctor checks, and unit/benchmark tests execute offline with zero cloud credentials |
| Validation scope | Schema & port/MTU validation, positive/negative reachability checks, RTT & packet-loss SLA checks, JUnit/CSV/TXT/JSON compilation, ledger tamper detection, and unit tests |

## 3. Architecture at a glance

### 1. Connectivity Assertion Evaluation State Machine

```mermaid
stateDiagram-v2
    [*] --> DeclarativeSpecs: Author 12 test-suites/*.yaml
    DeclarativeSpecs --> SchemaAndProtocolGate: Validate Port (1..65535), MTU (1280..9001), RTT & Loss
    SchemaAndProtocolGate --> InvalidSpecError: Schema / Range Violation
    SchemaAndProtocolGate --> AssertionEvaluator: All 12 Suites Valid
    AssertionEvaluator --> PositivePathCheck: expected_reachable=true (RTT & Loss SLA)
    AssertionEvaluator --> NegativePathCheck: expected_reachable=false (Deny / Unreachable SLA)
    PositivePathCheck --> ArtifactCompiler: Emit JSON, CSV, JUnit XML, TXT & SHA-256 Ledger
    NegativePathCheck --> ArtifactCompiler: Emit JSON, CSV, JUnit XML, TXT & SHA-256 Ledger
    ArtifactCompiler --> [*]
```

### 2. Multi-Cloud & Hybrid Connectivity Verification Journey

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '16px'}}}%%
journey
    title Connectivity Check Flow
    section Authoring
      Endpoints & ports: 5: NetEng
      RTT, loss & MTU: 5: NetEng
    section Validation
      Validate & SLAs: 5: CI_Runner
      Allow & deny checks: 5: SecOps
    section Reporting
      CSV, JUnit & TXT: 5: SRE
      SHA-256 ledger: 5: Auditor
```

### 3. Connectivity Capability Mindmap

```mermaid
mindmap
  root((Connectivity as Code))
    Providers
      aws-reachability (MTU 9001)
      azure-connectivity (MTU 1500)
      gcp-network-intelligence (MTU 1460)
      hybrid-vpn-bgp (MTU 1400)
    Protocols & Assertions
      TCP / UDP / HTTPS / DNS / BGP / ICMP
      Port Bounds 1..65535
      RTT Latency & Packet Loss SLA
      Positive Allow & Negative Deny
    Compiled Artifacts
      Per-Test Provider JSON
      Unified CSV Matrix
      JUnit XML & Summary TXT
      SHA-256 Audit Ledger
```

### 4. Source-to-Target Probe & SLA Matrix

```mermaid
flowchart LR
    subgraph Sources["Source Endpoints"]
        EKS["AWS EKS (10.10.1.24)"]
        DMZ["AWS DMZ (10.10.9.50)"]
        AKS["Azure AKS (10.20.1.15)"]
        GKE["GCP GKE (10.30.2.19)"]
        DC1["Lagos DC1 (172.24.10.2)"]
    end

    subgraph Targets["Target Endpoints & Protocols"]
        RDS["RDS Aurora TCP:5432"]
        KV["Azure KeyVault HTTPS:443"]
        DNS["GCP Cloud DNS DNS:53"]
        BGP["AWS Direct Connect BGP:179"]
    end

    EKS -->|Allow + SLA| RDS
    DMZ -.->|Expected Deny| RDS
    AKS -->|TLS + SLA| KV
    GKE -->|Low RTT| DNS
    DC1 -->|BGP Peering| BGP
```

### 5. Core Engine, Polyglot Probes & IaC Topology

```mermaid
flowchart TD
    subgraph Core["Python nettestctl Engine"]
        CLI["cli.py (validate / run / compile)"]
        Eval["evaluator.py (SLA & Deny Logic)"]
        Ledger["ledger/connectivity_chain.py (SHA-256)"]
        CLI --> Eval --> Ledger
    end

    subgraph Polyglot["Go / Rust / TypeScript Probes"]
        GoP["src/go_prober/prober.go"]
        RsP["src/rust_socket_checker/socket_check.rs"]
        TsR["src/ts_assertion_runner/runner.ts"]
    end

    subgraph IaC["Terraform & Rego Guardrails"]
        TF["infra/stacks/enterprise-connectivity-suite"]
        Rego["policies/connectivity_assertions.rego"]
    end

    CLI -.-> GoP & RsP & TsR
    CLI -.-> TF & Rego
```

All 45 unique Mermaid diagrams (5 core views above plus 40 specialized diagrams) are stored under `diagrams/` (`diagrams/reachability-matrix/`, `diagrams/probe-execution/`, `diagrams/dns-tls-bgp-verification/`, `diagrams/telemetry-and-compliance/`, and `diagrams/chaos-and-failover-paths/`).

## 4. Key design decisions

| Decision | Choice | Rejected alternative |
| --- | --- | --- |
| Declarative YAML test specs | Store assertions in `test-suites/*.yaml` with strict schema & bounds checks | Ad-hoc shell scripts with unvalidated endpoints and hardcoded ports |
| Positive & negative assertions | Explicitly evaluate both `expected_reachable: true` and `expected_reachable: false` | Testing only reachable paths and missing unintended open access |
| Latency & loss SLA evaluation | Fail assertions when `simulated_rtt_ms > max_rtt_ms` or `simulated_loss_pct > max_loss_pct` | Treating latency/loss breaches as informational noise |
| Multi-format reporting + SHA-256 ledger | Export provider JSONs, CSV matrix, JUnit XML, summary TXT, and a chained SHA-256 ledger | Console-only output without CI XML or tamper evidence |

## 5. Scope

- In scope: YAML connectivity suite parsing, schema and port (`1..65535`) / MTU (`1280..9001`) validation, positive and negative reachability evaluation, RTT and packet-loss SLA checks, provider JSON / CSV / JUnit XML / summary TXT compilation, SHA-256 ledger chaining and tamper verification, 5 Terraform modules + stack, OPA Rego guardrails, GitHub Actions CI workflow, 6 programming languages, 45 Mermaid diagram files under `diagrams/`, and 54 Markdown documents under `docs/`.
- Out of scope: live AWS Reachability Analyzer, Azure Connection Monitor, GCP Connectivity Tests, or BGP router API mutations.

## 6. Technology stack (6 programming languages)

| Language / Component | Location | Responsibility |
| --- | --- | --- |
| Python 3.11+ | `src/nettestctl/`, `ledger/`, `scripts/`, `tests/` | Core CLI (`validate`, `run`, `compile`), SLA/reachability evaluator, JUnit/CSV/TXT/JSON exporter, SHA-256 ledger, and unit/benchmark tests |
| Go | `src/go_prober/prober.go` | Timed TCP dial reachability probe utility |
| Rust | `src/rust_socket_checker/socket_check.rs` | Socket address resolver and connection timing checker |
| TypeScript | `src/ts_assertion_runner/runner.ts` | RTT SLA headroom calculator (`slaHeadroomMs`) |
| PowerShell | `scripts/verify_connectivity_windows.ps1` | Automated Windows validation, run, compile, doctor, and unit test runner |
| Bash | `scripts/run_polyglot_connectivity.sh` | POSIX verification runner across Python and optional Go/Rust/Node toolchains |

## 7. Quick start (zero cloud accounts or live APIs needed)

```bash
git clone https://github.com/Adamson-lab/network-connectivity-testing-as-code && cd network-connectivity-testing-as-code
PYTHONPATH=src python3 -m nettestctl.cli validate
PYTHONPATH=src python3 -m nettestctl.cli run
PYTHONPATH=src python3 -m nettestctl.cli compile
python3 scripts/doctor.py
python3 -m unittest discover -s tests -p "test_*.py" -v
```

## 8. Repository map

| Path | Content |
| --- | --- |
| `test-suites/` | 12 declarative YAML connectivity test suites across AWS, Azure, GCP, and Hybrid VPN/BGP |
| `src/nettestctl/` | Python CLI (`cli.py`) and reachability / RTT / packet-loss SLA evaluator (`evaluator.py`) |
| `src/go_prober/`, `src/rust_socket_checker/`, `src/ts_assertion_runner/` | Go, Rust, and TypeScript network probing and SLA headroom modules |
| `ledger/` | Tamper-evident SHA-256 hash chain (`ConnectivityAuditLedger`) |
| `generated/` | Provider-grouped JSON test results plus `unified-reports/` (`connectivity-results-matrix.csv`, `connectivity-junit-report.xml`, `connectivity-summary.txt`, `connectivity-audit-ledger.json`) |
| `infra/modules/`, `infra/stacks/` | 5 Terraform modules (`aws-reachability-probe`, `azure-connection-monitor`, `gcp-connectivity-test`, `hybrid-bgp-synthetic-agent`, `connectivity-evidence-sink`) and enterprise stack |
| `policies/`, `schema/`, `config/`, `templates/` | OPA Rego guardrails, JSON Schema, system defaults, and JUnit template |
| `scripts/`, `.github/workflows/` | Doctor preflight, evidence collector, Windows PowerShell & Bash runners, and GitHub Actions CI |
| `diagrams/`, `docs/` | 45 unique Mermaid `.mmd` diagrams across 5 subdirectories and 54 docs across 9 subdirectories |
| `tests/`, `benchmarks/` | Unit, negative/SLA failure, ledger tamper, and benchmark tests |

## 9. Validation status

| Check | Status | Notes |
| --- | --- | --- |
| Schema, port/MTU bounds & test suite validation | Tested | Verified via `PYTHONPATH=src python3 -m nettestctl.cli validate` and `tests/test_nettestctl.py` |
| Reachability, RTT & packet-loss SLA evaluation + JUnit/CSV/TXT/JSON export | Tested | Verified via `PYTHONPATH=src python3 -m nettestctl.cli compile` |
| SHA-256 audit ledger tamper detection | Tested | Verified via `tests/test_nettestctl.py` |
| Live `terraform validate` / `opa eval` | Not run here | Requires optional `terraform` and `opa` binaries |

## 10. License

MIT — see `LICENSE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and `SECURITY.md`. Contact: `favouradamson803@gmail.com`.
