import pdfplumber
import pandas as pd

pages = {
    "2022-23": 86,
    "2023-24": 89,
    "2024-25": 90,
    "2025-26": 90,
}
all_rows = []

for year, page_number in pages.items():
    with pdfplumber.open(f"data/udise_{year}.pdf") as pdf:
        text = pdf.pages[page_number].extract_text()

    for line in text.split("\n"):
        parts = line.split()
        if len(parts) >= 12 and all(p.isdigit() for p in parts[-12:]):
            name = " ".join(parts[:-12])
            if name == "":
                name = "Daman & Diu and Dadra & Nagar Haveli"
            all_rows.append([name, year] + parts[-12:])

    print(year, "done. Total rows:", len(all_rows))

columns = [
    "state", "year",
    "sec_boys", "sec_girls", "sec_total",
    "hs_boys", "hs_girls", "hs_total",
    "all_boys", "all_girls", "all_total",
    "grand_boys", "grand_girls", "grand_total",
]

df = pd.DataFrame(all_rows, columns=columns)
df[columns[2:]] = df[columns[2:]].astype(int)
df["gpi_secondary"] = (df["sec_girls"] / df["sec_boys"]).round(4)

fixes = {
    "Andaman and Nicobar Islands": "Andaman & Nicobar Islands",
    "Jammu and Kashmir": "Jammu & Kashmir",
    "Dadra and Nagar Haveli and": "Daman & Diu and Dadra & Nagar Haveli",
}
df["state"] = df["state"].replace(fixes)
print((df["sec_boys"] + df["sec_girls"] != df["sec_total"]).sum())
print(df["state"].value_counts().to_string())
df.to_csv("data/gpi_all_years.csv", index=False)