import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

DATASET_PATH = "blood_data.csv"
CHARTS_DIR = "../frontend/charts"

os.makedirs(CHARTS_DIR, exist_ok=True)

def load_dataset():
    try:
        df = pd.read_csv(DATASET_PATH)
        df.columns = ["recency", "frequency", "volume", "time", "donated"]
        return df
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return None

def generate_all_charts():
    df = load_dataset()
    if df is None:
        return {"error": "Dataset not found"}

    charts = {}

    # Chart 1 - Donation Distribution
    # Chart 1 - Donation Distribution
    fig, ax = plt.subplots(figsize=(6, 4))
    fig.patch.set_facecolor("#ffffff")
    colors = ["#cc0000", "#22c55e"]
    labels = ["Did Not Donate", "Donated"]
    values = df["donated"].value_counts().values
    wedges, texts, autotexts = ax.pie(
        values, labels=labels, colors=colors, autopct="%1.1f%%",
        startangle=90, wedgeprops={"edgecolor": "white", "linewidth": 2},
        textprops={"fontsize": 11, "color": "#333333"}
    )
    for autotext in autotexts:
        autotext.set_color("white")
        autotext.set_fontweight("bold")
    ax.set_title("Donation Distribution", fontsize=14, fontweight="bold",
                 color="#cc0000", pad=20)
    plt.tight_layout()
    plt.savefig(f"{CHARTS_DIR}/donation_distribution.png",
                bbox_inches="tight", facecolor="#ffffff", dpi=150)
    plt.close()
    charts["donation_distribution"] = "charts/donation_distribution.png"

    # Chart 2 - Frequency Distribution
    fig, ax = plt.subplots(figsize=(6, 4))
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    ax.hist(df["frequency"], bins=20, color="#cc0000", edgecolor="white", alpha=0.85)
    ax.set_title("Donation Frequency Distribution", fontsize=14,
                 fontweight="bold", color="#cc0000", pad=15)
    ax.set_xlabel("Number of Donations", color="#555555", fontsize=10)
    ax.set_ylabel("Number of Donors", color="#555555", fontsize=10)
    ax.tick_params(colors="#555555")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#dddddd")
    ax.spines["bottom"].set_color("#dddddd")
    ax.yaxis.grid(True, linestyle="--", alpha=0.4, color="#dddddd")
    ax.set_axisbelow(True)
    plt.tight_layout()
    plt.savefig(f"{CHARTS_DIR}/frequency_distribution.png",
                bbox_inches="tight", facecolor="#ffffff", dpi=150)
    plt.close()
    charts["frequency_distribution"] = "charts/frequency_distribution.png"

    # Chart 3 - Volume vs Frequency
    fig, ax = plt.subplots(figsize=(6, 4))
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    donated_mask = df["donated"] == 1
    ax.scatter(df[donated_mask]["frequency"], df[donated_mask]["volume"],
               c="#cc0000", alpha=0.7, s=35, edgecolors="none",
               label="Donated", zorder=3)
    ax.scatter(df[~donated_mask]["frequency"], df[~donated_mask]["volume"],
               c="#22c55e", alpha=0.5, s=35, edgecolors="none",
               label="Did Not Donate", zorder=2)
    ax.set_title("Frequency vs Total Volume Donated", fontsize=14,
                 fontweight="bold", color="#cc0000", pad=15)
    ax.set_xlabel("Number of Donations", color="#555555", fontsize=10)
    ax.set_ylabel("Total Volume (cc)", color="#555555", fontsize=10)
    ax.tick_params(colors="#555555")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#dddddd")
    ax.spines["bottom"].set_color("#dddddd")
    ax.yaxis.grid(True, linestyle="--", alpha=0.4, color="#dddddd")
    ax.xaxis.grid(True, linestyle="--", alpha=0.4, color="#dddddd")
    ax.set_axisbelow(True)
    ax.legend(facecolor="white", edgecolor="#dddddd",
              labelcolor="#333333", fontsize=9)
    plt.tight_layout()
    plt.savefig(f"{CHARTS_DIR}/volume_vs_frequency.png",
                bbox_inches="tight", facecolor="#ffffff", dpi=150)
    plt.close()
    charts["volume_vs_frequency"] = "charts/volume_vs_frequency.png"

    return charts

def get_dataset_stats():
    df = load_dataset()
    if df is None:
        return {}
    return {
        "total_records": int(len(df)),
        "total_donated": int(df["donated"].sum()),
        "donation_rate": round(float(df["donated"].mean()) * 100, 1),
        "avg_frequency": round(float(df["frequency"].mean()), 1),
        "avg_recency": round(float(df["recency"].mean()), 1),
        "avg_volume": round(float(df["volume"].mean()), 1),
        "max_donations": int(df["frequency"].max()),
        "total_volume_cc": int(df["volume"].sum())
    }

def get_interpretation(recency, frequency, volume, time):
    insights = []
    if recency <= 3:
        insights.append("Donated recently — high chance of donating again")
    elif recency <= 12:
        insights.append("Moderate recency — may donate with encouragement")
    else:
        insights.append("Long gap since last donation — needs outreach")
    if frequency >= 5:
        insights.append("Frequent donor — very committed")
    elif frequency >= 2:
        insights.append("Occasional donor — moderate commitment")
    else:
        insights.append("First time donor — needs motivation")
    if volume >= 1000:
        insights.append("High volume donated — dedicated donor")
    return insights

def predict_donation(recency: int, frequency: int, volume: int, time: int):
    df = load_dataset()
    if df is None:
        return {"error": "Dataset not found"}

    X = df[["recency", "frequency", "volume", "time"]]
    y = df["donated"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    accuracy = accuracy_score(y_test, model.predict(X_test))
    input_data = [[recency, frequency, volume, time]]
    prediction = model.predict(input_data)[0]
    probability = model.predict_proba(input_data)[0]

    feature_names = ["Recency", "Frequency", "Volume", "Time"]
    importances = model.feature_importances_

    return {
        "will_donate": bool(prediction),
        "probability": round(float(probability[1]) * 100, 1),
        "confidence": round(float(max(probability)) * 100, 1),
        "model_accuracy": round(float(accuracy) * 100, 1),
        "feature_importance": {
            name: round(float(imp) * 100, 1)
            for name, imp in zip(feature_names, importances)
        },
        "interpretation": get_interpretation(recency, frequency, volume, time)
    }

def get_karnataka_stats():
    try:
        df = pd.read_csv("karnataka_donors.csv")
        blood_group_counts = df["blood_group"].value_counts()

        fig, ax = plt.subplots(figsize=(5, 3))
        fig.patch.set_facecolor("#ffffff")
        ax.set_facecolor("#ffffff")
        colors = ["#cc0000", "#dd2222", "#ee4444", "#ff5555",
                  "#ff7777", "#ff9999", "#ffbbbb", "#ffdddd"]
        bars = ax.bar(blood_group_counts.index, blood_group_counts.values,
                      color=colors, edgecolor="white", linewidth=1.2, width=0.6)
        ax.set_title("Blood Group Distribution in Karnataka",
                     fontsize=13, fontweight="bold", color="#cc0000", pad=15)
        ax.set_xlabel("Blood Group", color="#555555", fontsize=10)
        ax.set_ylabel("Number of Donors", color="#555555", fontsize=10)
        ax.tick_params(colors="#555555")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#dddddd")
        ax.spines["bottom"].set_color("#dddddd")
        ax.yaxis.grid(True, linestyle="--", alpha=0.4, color="#dddddd")
        ax.set_axisbelow(True)
        for bar, val in zip(bars, blood_group_counts.values):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                   str(val), ha="center", va="bottom",
                   fontweight="bold", color="#cc0000", fontsize=8)
        plt.tight_layout()
        plt.savefig(f"{CHARTS_DIR}/karnataka_blood_groups.png",
                    bbox_inches="tight", facecolor="#ffffff", dpi=150)
        plt.close()

        return {
            "chart": "charts/karnataka_blood_groups.png",
            "most_common": blood_group_counts.index[0],
            "least_common": blood_group_counts.index[-1],
            "total_donors": int(len(df)),
            "city_count": int(df["city"].nunique())
        }
    except Exception as e:
        print(f"Error: {e}")
        return {}

def check_eligibility(age, weight, gender, last_donation_months,
                      has_disease, recent_surgery, is_pregnant,
                      on_medication, recent_tattoo):
    reasons = []

    if age < 18:
        reasons.append("Must be at least 18 years old")
    if age > 65:
        reasons.append("Must be under 65 years old")
    if weight < 50:
        reasons.append("Must weigh at least 50 kg")
    if last_donation_months != -1 and last_donation_months < 3:
        reasons.append("Must wait at least 3 months since last donation")
    if has_disease:
        reasons.append("Cannot donate with active disease like Hepatitis, HIV or Diabetes")
    if recent_surgery:
        reasons.append("Cannot donate within 3 months of major surgery")
    if is_pregnant and gender == "Female":
        reasons.append("Cannot donate during pregnancy or within 6 months of delivery")
    if on_medication:
        reasons.append("Cannot donate while on certain medications")
    if recent_tattoo:
        reasons.append("Cannot donate within 6 months of getting a tattoo")

    if len(reasons) == 0:
        return {
            "eligible": True,
            "message": "You are eligible to donate blood!",
            "reasons": []
        }
    else:
        return {
            "eligible": False,
            "message": "You are not eligible to donate blood at this time.",
            "reasons": reasons
        }