# SFA Field Execution & Route-to-Market Analytics

**Personal portfolio case study | Doan Ngoc Anh Tho | Synthetic data only**

## Business question
How can an FMCG Sales/RTM team spot execution gaps and resolve data-quality issues before its daily sales review? This case models SFA operations and analytics; it is not a PACE, Infosys, SAP or distributor-system implementation.

## Architecture
```mermaid
flowchart LR
    M[Outlet / route / SR master] --> V[Planned and completed visits]
    V --> S[SFA order headers and lines]
    S --> D[DMS order snapshots]
    D --> E[SAP order snapshots]
    M --> Q[Upload validation]
    S --> R[Order reconciliation]
    D --> R
    E --> R
    V --> A[SQL KPI views]
    S --> A
    Q --> T[Exception queue]
    R --> T
    A --> B[Power BI dashboard design]
```

## Explore the project
- [Open in Google Colab](https://colab.research.google.com/github/thodoan0208/sfa-rtm-field-execution-analytics/blob/main/notebooks/learning.ipynb) — run all cells to reproduce the synthetic pipeline.
- [Interactive dashboard (HTML source)](results/dashboard.html) — download and open in a browser locally to filter by region. GitHub displays HTML source, not a published website.
- [Power BI build guide](powerbi/DAX_and_model.md) — DAX and relationships; not a deployed report.
- [Vietnamese learning guide](docs/LEARNING_GUIDE_VI.md)
- [Operations and UAT runbook](docs/SFA_OPERATIONS_RUNBOOK.md)

## Reproduce
Python 3.10+; from project root:
```bash
pip install -r requirements.txt
python run_project.py
```
Or follow `notebooks/learning.ipynb` after extracting this package in your working directory. It runs the same script, and displays outputs. All CSV inputs are regenerated deterministically using seed 42; do not edit original files if you want repeatable results. SQLite needs no server.

## Results (synthetic, 28 days: 1–28 Nov 2026)
- 120 outlets, 12 routes, 6 distributors, 3 regions, 1,680 planned visits.
- Visit compliance 90.65%; strike rate 72.16%; productive calls per planned visit 65.42%.
- Route R12: 70.00% compliance and 58.16% strike rate; prioritise route review, then observe execution and verify outlet demand.
- 54 unique order exceptions: 14 missing DMS, 13 missing SAP, 1 missing SFA, 26 amount mismatches. These are mutually exclusive priority statuses, not a sum of all individual fault flags.
- 6 automated validation tests pass; two deliberately corrupted master-upload records are flagged (duplicate outlet and invalid assignment).

![Synthetic route KPIs](results/route_performance.png)

## Metrics and definitions
| Metric | Definition |
|---|---|
| Visit compliance | Completed planned visits / planned visits |
| Strike rate | Completed visits with captured order / completed visits |
| Productive-call ratio | Completed visits with order / planned visits (case convention; confirm company definition) |
| Order capture | Count of captured order IDs; not necessarily fulfilled sales |
| Active outlets | Distinct outlets with >=1 captured order in period |
| Numeric distribution (ND) | Distinct eligible outlets buying SKU / all 120 eligible outlets in period |
| SFA adoption | User activity relative to provisioned users; requires login/event logs not supplied here. Do not substitute strike rate for adoption. |

## Repository
- data/: generated source CSVs, master-upload staging, ticket examples, pricing/promotion/target templates
- sql/: SQLite KPI and reconciliation views
- results/: verified CSV outputs, SQLite database and chart
- powerbi/: DAX and model/dashboard blueprint; no .pbix, DAX not executed in Power BI
- docs/: Vietnamese implementation guide and UAT/support scenarios
- notebooks/: learning notebook

## Limitations
Synthetic, deliberately injected errors; one order per productive visit, all outlets eligible, no returns, cancellations, sync lags, GPS, device or login events. Real ND may use distinct eligible universe by SKU/category; verify with RTM. Real reconciliation needs currency, timing windows, order statuses, tax and mappings; never treat a missing record as proof of failure before cutoff. No production SFA access, vendor ticket or deployment is claimed.
