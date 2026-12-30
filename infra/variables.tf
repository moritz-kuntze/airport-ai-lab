variable "subscription_id" {
  description = "Azure subscription to deploy into."
  type        = string
}

variable "location" {
  description = "Azure region for all resources."
  type        = string
  default     = "germanywestcentral"
}

variable "alert_email" {
  description = "Email address that receives budget alerts."
  type        = string
}

variable "monthly_budget_eur" {
  description = "Monthly budget for the whole subscription."
  type        = number
  default     = 20

  validation {
    condition     = var.monthly_budget_eur > 0 && var.monthly_budget_eur <= 100
    error_message = "Budget must be between 1 and 100."
  }
}

variable "ops_repo_oidc_subject_prefix" {
  description = "OIDC subject prefix of the ops repository (immutable format), e.g. repo:owner@123/repo@456."
  type        = string

  validation {
    condition     = can(regex("^repo:[^/]+@[0-9]+/[^/]+@[0-9]+$", var.ops_repo_oidc_subject_prefix))
    error_message = "Use the immutable format repo:OWNER@OWNER-ID/REPO@REPO-ID."
  }
}
