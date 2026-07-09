import pandas as pd

excel_file = "data/Kenya Facility Master List_with workload(MHU).xlsx"

# Read the Excel sheet
df = pd.read_excel(excel_file, sheet_name="MFlist (2)")

# Save as CSV
csv_file = "data/Kenya Facility Master List_with workload(MHU).xlsx - MFlist.csv"
df.to_csv(csv_file, index=False)

print("CSV created successfully!")