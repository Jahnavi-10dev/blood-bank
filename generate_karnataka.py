import pandas as pd
import numpy as np
import random

np.random.seed(42)
random.seed(42)

n = 500

kannada_names = [
    "Rahul Gowda", "Priya Sharma", "Suresh Kumar", "Anitha Reddy", "Manjunath B",
    "Deepa Nair", "Venkatesh R", "Kavitha S", "Ravi Shankar", "Suma Hegde",
    "Arun Kumar", "Divya Menon", "Kiran Raj", "Pooja Shetty", "Ganesh Murthy",
    "Rekha Rao", "Santhosh Kumar", "Usha Kumari", "Naveen Gowda", "Meena Kulkarni",
    "Vikram Singh", "Ashwini K", "Prasad BN", "Nandini Rao", "Harish Babu",
    "Savitha MR", "Lokesh Kumar", "Chandrika P", "Sunil Patil", "Radha Krishna",
    "Abhishek Jain", "Sunitha Naik", "Ramesh Gowda", "Lalitha Devi", "Madhu Kumar",
    "Pushpa Rani", "Sridhar MK", "Veena Kumari", "Nagaraj BS", "Shobha Reddy",
    "Ajay Kumar", "Mamatha S", "Shiva Kumar", "Bhavana Raj", "Raju Naik",
    "Saritha Hegde", "Mahesh BK", "Geetha Menon", "Vinod Kumar", "Pallavi Rao",
    "Deepak Shetty", "Asha Kumari", "Rajesh Patil", "Suma Bhat", "Santosh Naik",
    "Kaveri Gowda", "Mohan Das", "Ranjitha MK", "Sudhir Kumar", "Latha Reddy"
]

cities = [
    "Bengaluru", "Mysuru", "Mangaluru", "Hubli", "Dharwad",
    "Belagavi", "Davangere", "Ballari", "Hassan", "Shivamogga",
    "Tumakuru", "Raichur", "Bidar", "Kolar", "Udupi"
]

blood_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
blood_weights = [0.28, 0.05, 0.23, 0.04, 0.08, 0.02, 0.27, 0.03]
genders = ["Male", "Female"]
gender_weights = [0.65, 0.35]

names = [random.choice(kannada_names) for _ in range(n)]
ages = np.random.randint(18, 65, n)
genders_list = random.choices(genders, weights=gender_weights, k=n)
blood_groups_list = random.choices(blood_groups, weights=blood_weights, k=n)
cities_list = random.choices(cities, k=n)
total_donations = np.random.exponential(scale=3, size=n).astype(int) + 1
total_donations = np.clip(total_donations, 1, 20)

df = pd.DataFrame({
    "name": names,
    "age": ages,
    "gender": genders_list,
    "blood_group": blood_groups_list,
    "city": cities_list,
    "total_donations": total_donations
})

df.to_csv("karnataka_donors.csv", index=False)
print(f"Karnataka dataset generated with {len(df)} records!")
print(df["blood_group"].value_counts())
print(df.head(10))