# SFA Operations & UAT Runbook (simulation)

## Daily operating rhythm
| Step | Owner | Control | Evidence |
|---|---|---|---|
| Validate approved outlet / route / SR master | Region RTM | Unique outlet ID and consistent assignment | data/master_upload_staging.csv, results/master_exceptions.csv |
| Prepare price/promotion/target upload | SFA specialist | Approved SKU, effective dates, nonnegative targets, no conflicting promo | templates in data/ |
| Review access and device tickets | SFA support | Verify role + territory, record issue, escalate to vendor | data/tickets.csv (examples) |
| Validate daily visit and order results | Sales analytics | Planned vs completed vs captured orders | results/route_kpis.csv |
| Match SFA, DMS, ERP orders | Integration support | Wait for cutoff; compare order key and value | results/reconciliation_exceptions.csv |

## Manual UAT plan — not executed
| Case | Expected outcome | Status |
|---|---|---|
| Active SR in assigned territory | Only authorized outlets visible | Not run |
| Duplicate outlet / invalid route | Upload rejected or quarantined | Automated dataset checks only |
| New SKU price effective date | Correct value on sample orders | Not run |
| Expired promotion | No discount applied | Not run |
| Missing DMS order | Exception after defined cutoff, ticket linked | Automated reconciliation check only |
| Release regression | Visit completion and order capture preserved | Not run |

## Data model and grain
| Dataset | Grain / key |
|---|---|
| outlets | One outlet per outlet_id |
| visits | One planned visit per visit_id |
| sfa_orders | One captured order per order_id; linked to visit_id |
| order_lines | One line per order_id + SKU |
| dms_orders / sap_orders | One system snapshot per order_id |
| master_upload_staging | Candidate outlet record; duplicate IDs intentionally injected |
| tickets | One example ticket per ticket_id |

## Findings and actions
R12 is lowest in both visit compliance and strike rate. Validate visit schedule, stock availability and actual field conditions with Sales/RTM. Reconciliation has 54 unique exception orders; resolve according to missing-system or value-mismatch status. No causal impact or actual business performance is claimed.
