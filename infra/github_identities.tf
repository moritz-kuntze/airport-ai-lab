# Identity that lets GitHub Actions in airport-ops-assistant sign in to Azure.
# OIDC: no client secret exists. Azure trusts only runs from the main branch of that repository.

data "azuread_client_config" "current" {}

data "azurerm_resource_group" "ops" {
  name = "rg-airport-ops-assistant"
}

resource "azuread_application" "github_ops" {
  display_name = "github-airport-ops-assistant"
  owners       = [data.azuread_client_config.current.object_id]
}

resource "azuread_service_principal" "github_ops" {
  client_id = azuread_application.github_ops.client_id
  owners    = [data.azuread_client_config.current.object_id]
}

resource "azuread_application_federated_identity_credential" "github_ops_main" {
  application_id = azuread_application.github_ops.id
  display_name   = "github-main"
  description    = "GitHub Actions runs on the main branch of airport-ops-assistant"
  audiences      = ["api://AzureADTokenExchange"]
  issuer         = "https://token.actions.githubusercontent.com"
  subject        = "${var.ops_repo_oidc_subject_prefix}:ref:refs/heads/main"
}

resource "azurerm_role_assignment" "github_ops_contributor" {
  scope                = data.azurerm_resource_group.ops.id
  role_definition_name = "Contributor"
  principal_id         = azuread_service_principal.github_ops.object_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_role_assignment" "github_ops_acr_push" {
  scope                = data.azurerm_resource_group.ops.id
  role_definition_name = "AcrPush"
  principal_id         = azuread_service_principal.github_ops.object_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_role_assignment" "github_ops_state" {
  scope                = "${azurerm_storage_account.tfstate.id}/blobServices/default/containers/${azurerm_storage_container.tfstate.name}"
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = azuread_service_principal.github_ops.object_id
  principal_type       = "ServicePrincipal"
}
