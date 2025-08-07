from typing import Dict, List

TEMPLATE_REGISTRY: Dict[str, Dict] = {
    "services_agreement": {
        "id": "services_agreement",
        "name": "Services Agreement",
        "description": "Professional services agreement for client-provider relationships",
        "category": "agreements",
        "icon": "file-text",
        "questions": [
            "Effective date (e.g., 20 July 2025)",
            "Client name",
            "Client address",
            "Signature name",
        ],
        # Map answer keys to placeholder replacements in docx
        "placeholder_keys": {
            "Effective date (e.g., 20 July 2025)": "________",  # first underline instance
            "Client name": "______________________________",  # broad underline pattern, we'll replace by first occurance
            "Client address": "______________________________",  # second occurrence maybe different lines
            "Signature name": "__________________",  # signature block
        },
        # map answer keys -> direct term replacements
        "term_keys": {
            "Client name": "Client",
        },
    },
    "nda": {
        "id": "nda",
        "name": "Non-Disclosure Agreement",
        "description": "Confidentiality agreement to protect sensitive information",
        "category": "agreements",
        "icon": "shield",
        "questions": [
            "Effective date",
            "Disclosing party name",
            "Receiving party name",
            "Confidential information description",
        ],
        "placeholder_keys": {
            "Effective date": "________",
            "Disclosing party name": "______________________________",
            "Receiving party name": "______________________________",
            "Confidential information description": "______________________________",
        },
        "term_keys": {
            "Disclosing party name": "Disclosing Party",
            "Receiving party name": "Receiving Party",
        },
    },
    "employment_contract": {
        "id": "employment_contract",
        "name": "Employment Contract",
        "description": "Standard employment agreement for new hires",
        "category": "contracts",
        "icon": "users",
        "questions": [
            "Employee name",
            "Company name",
            "Position title",
            "Start date",
            "Salary amount",
        ],
        "placeholder_keys": {
            "Employee name": "______________________________",
            "Company name": "______________________________",
            "Position title": "______________________________",
            "Start date": "________",
            "Salary amount": "______________________________",
        },
        "term_keys": {
            "Employee name": "Employee",
            "Company name": "Company",
        },
    },
    "consulting_agreement": {
        "id": "consulting_agreement",
        "name": "Consulting Agreement",
        "description": "Professional consulting services contract",
        "category": "agreements",
        "icon": "briefcase",
        "questions": [
            "Consultant name",
            "Client name",
            "Services description",
            "Rate per hour",
            "Project duration",
        ],
        "placeholder_keys": {
            "Consultant name": "______________________________",
            "Client name": "______________________________",
            "Services description": "______________________________",
            "Rate per hour": "______________________________",
            "Project duration": "______________________________",
        },
        "term_keys": {
            "Consultant name": "Consultant",
            "Client name": "Client",
        },
    },
    "lease_agreement": {
        "id": "lease_agreement",
        "name": "Lease Agreement",
        "description": "Rental property lease agreement",
        "category": "contracts",
        "icon": "home",
        "questions": [
            "Landlord name",
            "Tenant name",
            "Property address",
            "Monthly rent amount",
            "Lease start date",
            "Lease end date",
        ],
        "placeholder_keys": {
            "Landlord name": "______________________________",
            "Tenant name": "______________________________",
            "Property address": "______________________________",
            "Monthly rent amount": "______________________________",
            "Lease start date": "________",
            "Lease end date": "________",
        },
        "term_keys": {
            "Landlord name": "Landlord",
            "Tenant name": "Tenant",
        },
    },
} 