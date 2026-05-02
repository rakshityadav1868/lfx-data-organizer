import requests
import json

all_data = []

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
}

# Fetch MENTORS
print("📥 Fetching mentors...")
mentors_url = "https://api.mentorship.lfx.linuxfoundation.org/mentors/paginate"

for offset in range(0, 3000, 25):
    url = f"{mentors_url}?from={offset}&size=25&sortby=slug.keyword&order=asc"
    
    res = requests.get(url, headers=headers)
    data = res.json()

    hits = data["hits"]["hits"]

    if not hits:
        print(f"✅ Mentors fetch complete: {len(all_data)} records")
        break

    all_data.extend(hits)
    print(f"  Fetched {len(all_data)} total records...")

# Fetch MENTEES
print("\n📥 Fetching mentees...")
mentees_url = "https://api.mentorship.lfx.linuxfoundation.org/mentees/paginate"

for offset in range(0, 3000, 25):
    url = f"{mentees_url}?from={offset}&size=25&sortby=slug.keyword&order=asc"
    
    res = requests.get(url, headers=headers)
    data = res.json()

    hits = data["hits"]["hits"]

    if not hits:
        print(f"✅ Mentees fetch complete: {len(all_data)} total records")
        break

    all_data.extend(hits)
    print(f"  Fetched {len(all_data)} total records...")

print(f"\n✅ Total records: {len(all_data)}")

# Save file
with open("lfx_mentors.json", "w") as f:
    json.dump(all_data, f, indent=2)

print("✅ Saved to lfx_mentors.json")
