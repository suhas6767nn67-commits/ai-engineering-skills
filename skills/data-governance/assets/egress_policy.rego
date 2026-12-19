package ai.egress

# Default-deny AI data egress policy (Open Policy Agent / Rego)
# Input shape:
#   {
#     "tenant_id": "tenant-a",
#     "subject_tenant_id": "tenant-a",
#     "data_class": "internal",          # public | internal | confidential | restricted
#     "destination_provider": "internal-vllm",
#     "destination_region": "eu-west-1",
#     "zero_data_retention": true,
#     "pii_redacted": true,
#     "purpose": "rag_answer"
#   }

default allow := false

policy_version := "1.0.0"

approved_providers := {
    "internal-vllm",
    "provider-zdr-approved",
}

approved_regions := {
    "eu-west-1",
    "us-east-1",
}

approved_purposes := {
    "rag_answer",
    "classification",
    "summarization",
}

# Public data may flow to any approved provider & region for approved purposes
allow if {
    input.tenant_id == input.subject_tenant_id
    input.data_class == "public"
    input.destination_provider in approved_providers
    input.destination_region in approved_regions
    input.purpose in approved_purposes
}

# Internal or confidential data requires zero-data-retention (ZDR) + redacted PII
allow if {
    input.tenant_id == input.subject_tenant_id
    input.data_class in {"internal", "confidential"}
    input.destination_provider in approved_providers
    input.destination_region in approved_regions
    input.purpose in approved_purposes
    input.zero_data_retention == true
    input.pii_redacted == true
}

# Restricted data is allowed strictly on internal self-hosted inference only
allow if {
    input.tenant_id == input.subject_tenant_id
    input.data_class == "restricted"
    input.destination_provider == "internal-vllm"
    input.destination_region in approved_regions
    input.pii_redacted == true
}

deny_reasons contains "cross_tenant_access" if {
    input.tenant_id != input.subject_tenant_id
}

deny_reasons contains "unapproved_provider" if {
    not input.destination_provider in approved_providers
}

deny_reasons contains "missing_zdr" if {
    input.data_class in {"internal", "confidential"}
    input.zero_data_retention != true
}

deny_reasons contains "unredacted_pii" if {
    input.data_class != "public"
    input.pii_redacted != true
}

deny_reasons contains "restricted_external_egress" if {
    input.data_class == "restricted"
    input.destination_provider != "internal-vllm"
}
