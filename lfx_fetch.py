import requests
import json

all_data = []

headers = {
    "User-Agent": "Mozilla/5.0"
}

base_url = "https://api.mentorship.lfx.linuxfoundation.org/mentors/paginate"

for offset in range(0, 3000, 25):  # 3000 safe limit, auto stop ho jayega
    url = f"{base_url}?from={offset}&size=25&sortby=slug.keyword&order=asc"
    
    res = requests.get(url, headers=headers)
    data = res.json()

    hits = data["hits"]["hits"]

    if not hits:
        break

    all_data.extend(hits)
    print(f"Fetched {len(all_data)} records...")

print("✅ Total records:", len(all_data))

# Save file
with open("lfx_mentors.json", "w") as f:
    json.dump(all_data, f, indent=2)

print("✅ Saved to lfx_mentors.json")