# Access to the ops assistant's AI resources.
#
# 1. The deploy identity may grant exactly one role, only to service principals:
#    the Container App's managed identity needs "Cognitive Services OpenAI User"
#    to call the model. Nothing else can be assigned or removed.
# 2. The developer (you) gets the same data-plane role to try the model locally.

data "azurerm_role_definition" "openai_user" {
  name  = "Cognitive Services OpenAI User"
  scope = data.azurerm_subscription.current.id
}

locals {
  openai_user_role_guid = basename(data.azurerm_role_definition.openai_user.id)

  rbac_delegation_condition = <<-EOT
    (
     (
      !(ActionMatches{'Microsoft.Authorization/roleAssignments/write'})
     )
     OR
     (
      @Request[Microsoft.Authorization/roleAssignments:RoleDefinitionId] ForAnyOfAnyValues:GuidEquals {${local.openai_user_role_guid}}
      AND
      @Request[Microsoft.Authorization/roleAssignments:PrincipalType] ForAnyOfAnyValues:StringEqualsIgnoreCase {'ServicePrincipal'}
     )
    )
    AND
    (
     (
      !(ActionMatches{'Microsoft.Authorization/roleAssignments/delete'})
     )
     OR
     (
      @Resource[Microsoft.Authorization/roleAssignments:RoleDefinitionId] ForAnyOfAnyValues:GuidEquals {${local.openai_user_role_guid}}
      AND
      @Resource[Microsoft.Authorization/roleAssignments:PrincipalType] ForAnyOfAnyValues:StringEqualsIgnoreCase {'ServicePrincipal'}
     )
    )
  EOT
}

resource "azurerm_role_assignment" "github_ops_rbac_delegate" {
  scope                = data.azurerm_resource_group.ops.id
  role_definition_name = "Role Based Access Control Administrator"
  principal_id         = azuread_service_principal.github_ops.object_id
  principal_type       = "ServicePrincipal"
  condition            = local.rbac_delegation_condition
  condition_version    = "2.0"
  description          = "Deploy identity may assign only Cognitive Services OpenAI User, only to service principals."
}

resource "azurerm_role_assignment" "me_openai_user" {
  scope                = data.azurerm_resource_group.ops.id
  role_definition_name = "Cognitive Services OpenAI User"
  principal_id         = data.azurerm_client_config.current.object_id
  principal_type       = "User"
  description          = "Developer access to the ops assistant's models for local testing."
}
