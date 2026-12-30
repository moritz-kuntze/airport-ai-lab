# Read-only identity for terraform plan on pull requests of airport-ops-assistant.
# Trusted only for pull_request events; it can read, never change.

resource "azuread_application" "github_ops_plan" {
  display_name = "github-airport-ops-assistant-plan"
  owners       = [data.azuread_client_config.current.object_id]
}

resource "azuread_service_principal" "github_ops_plan" {
  client_id = azuread_application.github_ops_plan.client_id
  owners    = [data.azuread_client_config.current.object_id]
}

resource "azuread_application_federated_identity_credential" "github_ops_plan_pr" {
  application_id = azuread_application.github_ops_plan.id
  display_name   = "github-pull-request"
  audiences      = ["api://AzureADTokenExchange"]
  issuer         = "https://token.actions.githubusercontent.com"
  subject        = "${var.ops_repo_oidc_subject_prefix}:pull_request"
}

resource "azurerm_role_definition" "terraform_plan_reader" {
  name        = "Terraform Plan Reader (airport-ops-assistant)"
  scope       = data.azurerm_resource_group.ops.id
  description = "Read everything in the resource group, plus the two list actions azurerm needs to refresh state."

  permissions {
    actions = [
      "*/read",
      "Microsoft.App/containerApps/listSecrets/action",
      "Microsoft.OperationalInsights/workspaces/sharedKeys/action",
    ]
  }

  assignable_scopes = [data.azurerm_resource_group.ops.id]
}

resource "azurerm_role_assignment" "github_ops_plan_reader" {
  scope              = data.azurerm_resource_group.ops.id
  role_definition_id = azurerm_role_definition.terraform_plan_reader.role_definition_resource_id
  principal_id       = azuread_service_principal.github_ops_plan.object_id
  principal_type     = "ServicePrincipal"
}

resource "azurerm_role_assignment" "github_ops_plan_state_reader" {
  scope                = "${azurerm_storage_account.tfstate.id}/blobServices/default/containers/${azurerm_storage_container.tfstate.name}"
  role_definition_name = "Storage Blob Data Reader"
  principal_id         = azuread_service_principal.github_ops_plan.object_id
  principal_type       = "ServicePrincipal"
}

output "github_ops_plan_client_id" {
  description = "Client ID of the read-only plan identity for airport-ops-assistant pull requests."
  value       = azuread_application.github_ops_plan.client_id
}
