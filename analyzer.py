import json
from collections import defaultdict


def extract_organization(project_name):
    """
    Extract organization name from project name.
    
    Handles formats:
    - "Foundation: Org - Title" → "Org"
    - "Foundation - Org: Title" → "Org"
    - "CNCF: Kyverno - Test..." → "Kyverno"
    - Fallback to first meaningful segment if format is inconsistent
    """
    if not project_name or not isinstance(project_name, str):
        return "Unknown"
    
    project_name = project_name.strip()
    
    # Try pattern: "Foundation: Org - Title"
    if ": " in project_name and " - " in project_name:
        parts = project_name.split(": ", 1)
        if len(parts) == 2:
            after_colon = parts[1]
            # Extract org from "Org - Title"
            org_parts = after_colon.split(" - ")
            if org_parts:
                org = org_parts[0].strip()
                if org:
                    return org
    
    # Try pattern: "Foundation - Org: Title"
    if " - " in project_name and ":" in project_name:
        first_dash_idx = project_name.find(" - ")
        first_colon_idx = project_name.find(":")
        
        if first_dash_idx < first_colon_idx:
            # " - " comes before ":"
            org = project_name[first_dash_idx + 3:first_colon_idx].strip()
            if org:
                return org
    
    # Try pattern: "Foundation - Org - Title"
    if project_name.count(" - ") >= 2:
        parts = project_name.split(" - ")
        if len(parts) >= 2:
            org = parts[1].strip()
            if org:
                return org
    
    # Fallback: first meaningful segment
    segments = project_name.split(" - ")
    if segments:
        org = segments[0].strip()
        # Remove common prefixes
        for prefix in ["CNCF", "Cloud Native", "Foundation"]:
            if org.startswith(prefix):
                org = org[len(prefix):].strip()
        if org:
            return org
    
    return "Unknown"


# Load data
with open("lfx_mentors.json") as f:
    data = json.load(f)

# Track unique projects per organization (using set to deduplicate)
org_projects = defaultdict(set)
project_full_names = {}  # To store full project names for reference

# Process mentors (profiles)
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
            org_projects[org].add(project_name)
            project_full_names[project_name] = org
    
    # Extract from direct projects (mentees)
    projects = user.get("projects") or []
    for project in projects:
        project_name = project.get("name")
        
        if not project_name:
            continue
        
        org = extract_organization(project_name)
        org_projects[org].add(project_name)
        project_full_names[project_name] = org

# Build final dictionary with counts
org_counts = {org: len(projects) for org, projects in org_projects.items()}

# Sort by count (descending)
sorted_orgs = dict(sorted(org_counts.items(), key=lambda x: x[1], reverse=True))

# Save results
with open("lfx_analysis.json", "w") as f:
    json.dump(sorted_orgs, f, indent=2)

# Print summary
print(f"✅ Analysis complete!")
print(f"✅ Found {len(sorted_orgs)} organizations")
print(f"\nTop 10 organizations by project count:")
for i, (org, count) in enumerate(list(sorted_orgs.items())[:10], 1):
    print(f"  {i}. {org}: {count} unique projects")
print(f"\n✅ Results saved to lfx_analysis.json")

print("✅ Done. Check lfx_analysis.json")