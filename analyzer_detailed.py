import json
import re
from collections import defaultdict


def extract_organization(project_name):
    """
    Extract organization name from project name.
    
    Handles formats:
    - "CNCF - Karmada: Title" → "Karmada"
    - "CNCF: Kyverno - Title" → "Kyverno"
    - "Foundation: Org - Title" → "Org"
    
    Returns just the org name, not the foundation prefix.
    """
    if not project_name or not isinstance(project_name, str):
        return "Unknown"
    
    project_name = project_name.strip()
    
    # Pattern: "Foundation - Org: Title" → extract "Org"
    # Example: "CNCF - Karmada: Karmada supports..."
    if " - " in project_name and ":" in project_name:
        first_dash_idx = project_name.find(" - ")
        first_colon_idx = project_name.find(":")
        
        if first_dash_idx < first_colon_idx:
            # Extract between " - " and ":"
            org = project_name[first_dash_idx + 3:first_colon_idx].strip()
            if org:
                return org
    
    # Pattern: "Foundation: Org - Title" → extract "Org"
    # Example: "CNCF: Kyverno - Test..."
    if ": " in project_name and " - " in project_name:
        colon_idx = project_name.find(": ")
        dash_idx = project_name.find(" - ", colon_idx)
        
        if dash_idx > colon_idx:
            # Extract between ": " and " - "
            org = project_name[colon_idx + 2:dash_idx].strip()
            if org:
                return org
    
    # Pattern: "Foundation: Org" (no dash) → extract "Org"
    if ": " in project_name and " - " not in project_name:
        parts = project_name.split(": ")
        if len(parts) == 2:
            org = parts[1].strip()
            if org:
                return org
    
    # Fallback: return first segment before " - "
    if " - " in project_name:
        org = project_name.split(" - ")[0].strip()
        if org:
            return org
    
    return "Unknown"


def extract_year_term(project_name):
    """
    Extract year and term from project name.
    Format: "(YYYY Term T)" where T is 1, 2, or 3
    
    Returns:
    - tuple: (year, term_name) or (None, None) if not found
    """
    if not project_name or not isinstance(project_name, str):
        return None, None
    
    term_map = {
        "1": "Spring",
        "2": "Summer",
        "3": "Fall"
    }
    
    # Look for pattern: (YYYY Term T)
    match = re.search(r"\((\d{4})\s+Term\s+(\d)\)", project_name)
    
    if match:
        year = int(match.group(1))
        term_num = match.group(2)
        term_name = term_map.get(term_num)
        return year, term_name
    
    return None, None


# Load data
with open("lfx_mentors.json") as f:
    data = json.load(f)

# Store detailed organization data
# Use sets to track unique projects and terms separately
org_details = defaultdict(lambda: {
    "title": "",
    "projects": set(),  # All unique projects
    "terms": set()      # Only terms that have dates
})

# Process all data
for item in data:
    user = item.get("_source", {})
    
    # Extract from profiles (mentors)
    profiles = user.get("profiles") or []
    for profile in profiles:
        if profile is None:
            continue
        
        projects = profile.get("projects") or []
        for project in projects:
            project_name = project.get("name")
            
            if not project_name:
                continue
            
            org = extract_organization(project_name)
            year, term = extract_year_term(project_name)
            
            # Store org info
            if org != "Unknown":
                org_details[org]["title"] = org
                org_details[org]["projects"].add(project_name)  # Add project (with or without date)
                
                # Only add term if it has a date
                if year and term:
                    org_details[org]["terms"].add(f"{year} {term}")
    
    # Extract from direct projects (mentees)
    projects = user.get("projects") or []
    for project in projects:
        project_name = project.get("name")
        
        if not project_name:
            continue
        
        org = extract_organization(project_name)
        year, term = extract_year_term(project_name)
        
        # Store org info
        if org != "Unknown":
            org_details[org]["title"] = org
            org_details[org]["projects"].add(project_name)  # Add project (with or without date)
            
            # Only add term if it has a date
            if year and term:
                org_details[org]["terms"].add(f"{year} {term}")

# Build final JSON structure
final_result = {}

for org_name, details in sorted(org_details.items()):
    final_result[org_name] = {
        "org_title": details["title"],
        "terms": sorted(list(details["terms"])),
        "total_projects": len(details["projects"]),
        "projects": sorted(list(details["projects"]))[:10]  # Show first 10 projects
    }

# Save results
with open("lfx_analysis_detailed.json", "w") as f:
    json.dump(final_result, f, indent=2)

# Print summary
print(f"✅ Detailed analysis complete!")
print(f"✅ Found {len(final_result)} organizations")
print(f"\nSample organization structure:")
sample_org = next(iter(final_result.items()))
print(json.dumps({sample_org[0]: sample_org[1]}, indent=2))
print(f"\n✅ Results saved to lfx_analysis_detailed.json")
