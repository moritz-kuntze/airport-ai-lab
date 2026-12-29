## Infrastructure (Terraform)
1. Install Terraform and the Azure CLI
2. `az login` (personal subscription, MFA required)
3. Copy `infra/terraform.tfvars.example` to `infra/terraform.tfvars` and fill in values
4. `cd infra`, then `terraform init` and `terraform plan "-out=main.tfplan"`
5. Review the plan, then `terraform apply main.tfplan`

State is local for now (moves to Azure Storage in Stage 3). Only run Terraform from one machine.

## Progress
- [x] Phase 0 – Environment & tooling
- [x] Terraform Lab 1 – Resource group and subscription budget
- [x] Phase 1 – Python fundamentals (Lessons 1–6)
- [ ] Stage 3 – Walking skeleton (FastAPI, Docker, deployment to Azure)

## Usage
- `uv run airport-ai-lab report data/sample_flights.json` – daily report from a flight file
- `uv run airport-ai-lab live` – aircraft around Hamburg Airport right now
- `uv run airport-ai-lab settings` – active settings (secrets hidden)
