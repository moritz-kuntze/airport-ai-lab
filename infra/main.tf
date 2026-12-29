locals {
  tags = {
    project    = "airport-ai-lab"
    managed_by = "terraform"
    owner      = "moritz-kuntze"
  }
}

data "azurerm_subscription" "current" {}

resource "azurerm_resource_group" "lab" {
  name     = "rg-airport-ai-lab"
  location = var.location
  tags     = local.tags
}

resource "azurerm_consumption_budget_subscription" "lab" {
  name            = "budget-airport-ai-lab"
  subscription_id = data.azurerm_subscription.current.id
  amount          = var.monthly_budget_eur
  time_grain      = "Monthly"

  time_period {
    start_date = "2027-01-01T00:00:00Z"
  }

  notification {
    enabled        = true
    threshold      = 50
    operator       = "GreaterThan"
    threshold_type = "Actual"
    contact_emails = [var.alert_email]
  }

  notification {
    enabled        = true
    threshold      = 90
    operator       = "GreaterThan"
    threshold_type = "Actual"
    contact_emails = [var.alert_email]
  }

  notification {
    enabled        = true
    threshold      = 100
    operator       = "GreaterThan"
    threshold_type = "Forecasted"
    contact_emails = [var.alert_email]
  }
}
