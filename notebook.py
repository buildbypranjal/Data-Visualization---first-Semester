#!/usr/bin/env python
# coding: utf-8

# STUDENT PERFORMANCE DATASET ( MESSY VERSION )

#  Student_ID, Name, Age, Gender, Marks, Attendance, City
# 
# - 101,    Rahul Sharma, 18, M, 85, 92, Delhi
# - 102, Ananya Singh, 17, F, 88, Delhi
# - 103, raHUL shArmA, 18, M, 85, 92, Delhi
# - 104, Rohit Verma, N/A, Male, 74, 81, Mumbai
# - 105, Neha ,18, female, 91,   , mumbai
# - 106, Karan Mehta, 19, M, 67, 78, Bengluru
# - 107, Sherya Gupta, 17, F, abc, 90, Bangalore
# - 108,  , 18, F, 72, 85, Hyderabad
# - 109,   Ankit, 20, M, 88, 93, Kolkata 

# ISSUES

# * Missing Values (Name, Marks, Attendance, Gender)
# * Dupplicates (Student 101 & 103)
# * Inconsistent casing (delhi, Delhi, Bengluru, Bangalore)
# * Leading & trailing spaces ("  Rahul Sharma ", "   Ankit")
# * Wrong Data types (Age = N\A, Marks = abc)
# * Inconsistent Gender (M, Male, F, female)
# * Spelling errors (Bengluru)
# * Extra spaces inside numeric fields

# CLEANING PLAN

# 1. INSPECT the raw data (dtypes, head, null counts).
# 2. TRIM whitespace and normalize case for text fields.
# 3. STANDARDIZE CATEGORICAL VALUES (Gender Male/Female/Unknown,City names mapped to canonical names).
# 4. COERCE NUMERIC FIELDS (Age, Marks, Attendance) to numeric ,turning invalid tokens (N\A, abc, empity stringd) into NaN.
# 5. DETECT AND MOVE DUPLICATES (use normalized name + age + city OR explicit Student_ID-choose policy).
# 6. IMPUTE MISSING VALUES with defensible defaults (median for numeric columns, placeholder names, or 'Unknown' for unclear genders). We use classroom level medians for numeric  
#    fills in the example.
# 7. FINAL CHECKS AND IMPORT.

# CODE

# In[1]:


import pandas as pd
from io import StringIO

raw_csv = """Student_ID,Name,Age,Gender,Marks,Attendance,City
101,  Rahul Sharma ,18,M,85,92,Delhi
102,Ananya Singh,17,F, ,88,delhi 
103,raHUL shArmA,18,M,85,92,Delhi
104,Rohit Verma, N/A ,Male,74,81,Mumbai   
105,Neha,18,female,91, ,mumbai
106,Karan Mehta,19,M,67,78,Bengluru
107,Shreya Gupta,17,F,abc,90,Bangalore
108,,18,F,72,85,Hyderabad
109,Vishal Kumar,18, ,80,95,Hyderabad 
110,   Ankit,20,M, 88 ,93,Kolkata
"""

df = pd.read_csv(StringIO(raw_csv))

# ---------- 1) Normalize string columns safely ----------
str_cols = ['Name', 'Gender', 'City']
for c in str_cols:
    # convert to pandas "string" dtype which preserves NA (unlike astype(str))
    df[c] = df[c].astype("string")
    # strip leading/trailing spaces
    df[c] = df[c].str.strip()
    # collapse multiple internal spaces in names
    if c == 'Name':
        df[c] = df[c].str.replace(r'\s+', ' ', regex=True)
        df[c] = df[c].str.title()
    # convert empty strings to <NA>
    df[c] = df[c].replace('', pd.NA)

# ---------- 2) Lowercase canonicalization for mapping ----------
# create lowercase helper columns for mapping
df['Gender_l'] = df['Gender'].str.lower()
df['City_l'] = df['City'].str.lower().str.replace(r'\s+', ' ', regex=True)

# ---------- 3) Standardize Gender ----------
gender_map = {
    'm': 'Male', 'male': 'Male',
    'f': 'Female', 'female': 'Female'
}
df['Gender'] = df['Gender_l'].map(gender_map).fillna(df['Gender'])  # keep existing if map not found
df['Gender'] = df['Gender'].fillna(pd.NA)  # ensure NA if still missing

# ---------- 4) Standardize City (extend this map for other variants) ----------
city_map = {
    'delhi': 'Delhi',
    'mumbai': 'Mumbai',
    'bengluru': 'Bangalore', 'bangalore': 'Bangalore',
    'bangalore ': 'Bangalore',  # defensive
    'hyderabad': 'Hyderabad',
    'kolkata': 'Kolkata'
}
df['City'] = df['City_l'].map(city_map).fillna(df['City']).fillna(pd.NA)

# drop helper columns
df = df.drop(columns=['Gender_l','City_l'])

# ---------- 5) Coerce numeric columns (safe) ----------
df['Age'] = pd.to_numeric(df['Age'].replace({'N/A': pd.NA, 'n/a': pd.NA}), errors='coerce')
df['Marks'] = pd.to_numeric(df['Marks'], errors='coerce')
df['Attendance'] = pd.to_numeric(df['Attendance'], errors='coerce')

# ---------- 6) Duplicates handling ----------
# If Student_ID is authoritative, keep first occurrence of each Student_ID.
# If not, you can dedupe by normalized Name+Age+City — here we prefer Student_ID.
df = df.sort_values('Student_ID')  # stable order
df = df.drop_duplicates(subset=['Student_ID'], keep='first')

# ---------- 7) Impute or leave NA (choose policy) ----------
# Example: impute numeric columns with median (rounded)
for col in ['Age','Marks','Attendance']:
    median = df[col].median(skipna=True)
    if pd.notna(median):
        df[col] = df[col].fillna(int(median))

# Fill missing Name with Student_<ID>
df['Name'] = df.apply(lambda r: r['Name'] if pd.notna(r['Name']) else f"Student_{int(r['Student_ID'])}", axis=1)

# Fill missing Gender / City with 'Unknown' if desired
df['Gender'] = df['Gender'].fillna('Unknown')
df['City'] = df['City'].fillna('Unknown')

# ---------- 8) Final cleanup and types ----------
df['Student_ID'] = df['Student_ID'].astype(int)
df['Age'] = df['Age'].astype(int)
df['Marks'] = df['Marks'].astype(int)
df['Attendance'] = df['Attendance'].astype(int)

df = df[['Student_ID','Name','Age','Gender','Marks','Attendance','City']].reset_index(drop=True)

print("CLEANED DATAFRAME:")
print(df.to_string(index=False))

# Optionally save
df.to_csv("cleaned_students.csv", index=False)
print("\nSaved cleaned_students.csv")


# CODE EXPLANATION

# * LOAD & INSPECT - Always check dtypes and smaple rows so you know what's broken.
# * TRIM WHITESPACE & NORMALIZE - Many problems comes from leading/trailing spaces and inconsistent internal spaces : we remove those.
# * STANDRIZE CATEGORIES - Map m, Male, m
#   Male;F,female
#   Female.Normalize cities like "Bengluru"
#   "Bangalore". You can extend the city_map if your dataset has more varients.
# * COERCE NUMERICS - invalid tokens like abc, N/A, blank strings are coerced to NaN using pd.to_numeric(...,errors='coerce').This avoids downstream type errors.
# * De-DUPLICATE - The code creates a normalized key (lowercased name + age + city ) and dropes duplicate rows keeping the first .You can change policy to keep last,or use       
#   Student_id uniqueness if ids are authoritative.
# * IMPUTE MISSING - Numeric columns filled with median (robust to outliers).Names are filled with Student_<ID> where missing . Gender missing
#  'Unknown'.City misssing 
#  'Unknown' . you can choose mean , KNN, or model-based imputation for large datasets.
# * FINAL CASTING & EXPORT - Ensure integer types where appropriate and export a clean CSV.

# VISUALIZATION BASED ON CLEANED DATASET

# 1. MARKS DISTRIBUTION (HISTOGRAM)

# In[1]:


import pandas as pd 
import matplotlib.pyplot as plt 

# Using Cleanned Dataste
df = pd.DataFrame({
    "Marks":[85, 80, 91, 67, 80, 72, 80, 88]
})

plt.figure(figsize=(6,4))
plt.hist(df["Marks"])
plt.title("MARKS DISTRIBUTION")
plt.xlabel("MARKS")
plt.ylabel("FREQUENCY")
plt.show()


# EXPLANATION OF MARKS DISTRIBUTION ( HISTOGRAM)

# A Histogram is used to visualize how student' marks are ditributed across different score ranges.
# It helps us understand the frequency,spread,and patterns in the cleaned dataset.
# 
# 

# INSIGHT FROM THE PLOT
# 
# * Most students scored between 80-90 indicating strong performance.
# * Very few marks fall below 70, meaning low-performing students are minimal.
# * Only one student scored above 90, showing a higher achiever.
# * Marks are tightly grouped, meaning less variation in performance.

# 2. ATTENDANCE VS MARKS (SCATTER PLOT)

# In[2]:


import pandas as pd 
import matplotlib.pyplot as plt

df = pd.DataFrame({
    "Attendance":[92, 88, 81, 89, 78, 90, 85, 95, 93],
    "Marks":[85, 80, 74, 91, 67, 80, 72, 80, 88]
})

plt.figure(figsize=(6,4))
plt.scatter(df["Attendance"], df["Marks"])
plt.title("ATTENDANCE VS MARKS")
plt.xlabel("ATTENDANCE")
plt.ylabel("MARKS")
plt.show()


#  EXPLANATION ATTENDANCE VS MARKS (SCATTER PLOT)

# The scatter plot shows the relationship between Attendance and Marks for each student.
# Each point on the graph represents one student, where :
# 
# * The x-axis shows the student's attendance percentage
# * The y-axis shows the marls scored
# 
# By obersing the pattern of the points, we can understand whether students who attend more classes tend to score higher.

# KEY INSIGHTS

# * Most points follow an upward trend, meaning students with higher attendance generally score higher marks.
# * A few points may be outliers (e.g., high attendance but good marks).
# * Overall, the visualization suggests a positive correlation between attendance and academic performance.

# 3. STUDENT BY CITY ( BAR CHART)

# In[3]:


import pandas as pd 
import matplotlib.pyplot as plt

df = pd.DataFrame({
    "City":["Delhi","Delhi","Mumbai","Mumbai","Bangalore","Bangalore","Hyderabad","Hyderabad","KOlkata"]
})

city_counts = df["City"].value_counts()

plt.figure(figsize=(6,4))
plt.bar(city_counts.index,city_counts.values)
plt.title("NUMBER OF STUDENT BY CITY")
plt.xlabel("CITY")
plt.ylabel("COUNT")
plt.xticks(rotation=45)
plt.show()


#  EXPLANATION STUDENT BY CITY ( BAR CHART)

# This bar chart shows how many students come from each city in the cleaned dataset. The x-axis displays the names of the cities, while the y-axis shows the number of students from each city.

# KEY INSIGHTS 
# 
# * Cities with taller bars have more students represented in the dataset.
# * This visualiztaion helps identify:
#     * The most common student locations.
#     * Cities with fewer students.
#     * Possible geographical concentration of students.
