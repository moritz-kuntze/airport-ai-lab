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
