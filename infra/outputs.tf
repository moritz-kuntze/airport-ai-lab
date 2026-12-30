output "resource_group_name" {
  value = azurerm_resource_group.lab.name
}

output "location" {
  value = azurerm_resource_group.lab.location
}

output "state_resource_group_name" {
  value = azurerm_resource_group.tfstate.name
}

output "state_storage_account_name" {
  value = azurerm_storage_account.tfstate.name
}

output "github_ops_client_id" {
  value = azuread_application.github_ops.client_id
}

output "tenant_id" {
  value = data.azuread_client_config.current.tenant_id
}
