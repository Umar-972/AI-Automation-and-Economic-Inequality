#-------------------------
# Import libs
#-------------------------

import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
from typing import Final
from questionary import Style, Separator, questionary
import sys
import time

"""
========
  TODO 
========

1) Add questionary selection, where people can select what graphs they want to see
use something along the line of 
choice = questionary.select("What do you want to see?",choices=["a", "b", "c"]).ask()

2) Add  error handleing to remove any possible way of getting ZeroDivisionError

3) Add better names to the graphs instead of just 'Figx.png' --> 'SimpleDescriptiveName_(Figx).png'
 
"""
#-------------------------
# Create vars
#-------------------------

employment_status   :Final[list] = ["Full-time employee", "Part-time employee", "Self-employed"]
unemployment_status :Final[str]  = "Unemployed"
student             :Final[str]  = "Student"
retired             :Final[str]  = "Retired"
consent             :Final[str]  = "Yes, I agree"
EMPLOYMENT_STATUS   :Final[str]  = "What is your current employment status?"
HIGHEST_EDUCATION   :Final[str]  = "Q4. What is your highest level of education?"
EVER_USED_AI        :Final[str]  = "Q5. Have you ever used generative AI for work?"
AGE                 :Final[str]  = "What is your age?"
FREQUENCY_USE       :Final[str]  = "Q6. How frequently do you use generative AI?"

custom_style = Style([
    ("pointer", "fg:#ff0066 bold"),        # style of the arrow (»)
    ("highlighted", "fg:#ff0066 bold underline"),  # Text when highlighted
    ("answer", "fg:#00ff00 bold"),         # Text after you press Enter
    ("qmark", "fg:#673ab7 bold"),          # The '?' symbol
])

#-------------------------
# Subprograms and Classes
#-------------------------

class BlankLine(Separator): # Creates a completly balnck line by usieng Separator, from questionary, as its base
    def __init__(self):
        super().__init__(" ")
        
def failsafe() -> dict[str, Path]:
    BASE_DIR = Path(__file__).resolve().parent
    PROJECT_DIR = BASE_DIR.parent
    DATA_DIR = BASE_DIR / "Data Files"

    files = {
        # Located in Data Analysis
        "data": PROJECT_DIR / "data.csv",
        
        # Located in Scripts for Graphs / Data Files
        "annual": DATA_DIR / "Unemployment_rate_annual.csv",
        "quarterly": DATA_DIR / "Unemployment_rate_quarterly.csv",
        "monthly": DATA_DIR / "Unemployment_rate_monthly.csv",
        "historical": DATA_DIR / "UNRTUKA.csv",
    }

    for name, file_path in files.items():
        if not file_path.is_file():
            raise FileNotFoundError(
                f"Missing required file '{name}': {file_path}"
            )

    return files

def to_df(path, consent):

    # keep_default_na=False stops pandas turning the text "N/A" into a missing value
    df = pd.read_csv(path, encoding="utf-8", keep_default_na=False)

    # Makes a True/False list (True if they consent)
    agreed = df["Do you agree to participate?"] == consent

    # Counts how many people did and didn't give consent
    consent_given = int(agreed.sum())
    no_consent    = int((~agreed).sum())

    # Keep rows of people who consent
    df = df[agreed]
    
    # Remove columns that are not needed
    df = df.drop(columns=["Submission ID", "Respondent ID", "Submitted at"])

    
    return df, consent_given, no_consent

def employed_unemployed(df):

    # Seperate emplyed & unemployed datasets
    full_time_employed          = df[EMPLOYMENT_STATUS] == "Full-time employee"
    part_time_employed          = df[EMPLOYMENT_STATUS] == "Part-time employee"
    self_employed               = df[EMPLOYMENT_STATUS] == "Self-employed"
    unemployed                  = df[EMPLOYMENT_STATUS] == "Unemployed and currently seeking work"
    students                    = df[EMPLOYMENT_STATUS] == "Student"
    retirees                    = df[EMPLOYMENT_STATUS] == "Retired"

    # Turn datasets into proper DataFrames
    df_full_time_employed   = df[full_time_employed]
    df_part_time_employed   = df[part_time_employed]
    df_self_employed        = df[self_employed]
    df_unemployed           = df[unemployed]
    df_students             = df[students]
    de_retirees             = df[retirees]

    pie_val = [len(df_full_time_employed), len(df_part_time_employed), len(df_self_employed), len(df_unemployed), len(df_students), len(de_retirees)]

    return df_full_time_employed, df_part_time_employed, df_self_employed, df_unemployed, df_students, de_retirees, pie_val

def parse_unemployed_csv_anual(unemployment_data_file):
    # Anual data lines 1-55
    df_unemployment_anual       = pd.read_csv(unemployment_data_file, header=None, nrows=55)

    years       = df_unemployment_anual[0].tolist()
    rates_anual = df_unemployment_anual[1].tolist()

    # final 5 years
    final_5_yr      = df_unemployment_anual.iloc[-5:, 0].astype(int).to_list()
    final_5_rates   = df_unemployment_anual.iloc[-5:, 1].to_list()

    return df_unemployment_anual, years, rates_anual, final_5_yr, final_5_rates

def parse_unemployed_csv_quarterly(unemployment_data_file):
    # Quarterly data lines 56-275
    df_unemployment_quarterly   = pd.read_csv(unemployment_data_file, header=None)

    quarters        = df_unemployment_quarterly[0].to_list()
    rates_quarterly = df_unemployment_quarterly[1].to_list()

    return df_unemployment_quarterly, quarters, rates_quarterly

def parse_unemployed_csv_monthly(unemployment_data_file):
    # Monthly data lines 278-936
    df_unemployment_monthly = pd.read_csv(unemployment_data_file,header=None)
    return df_unemployment_monthly

def ask_question():
    while True:
        choice = questionary.select("\nWhat do you want to see? (Use up/down keys to select): ",
            choices=[
                Separator("───x Data from survey x───"),
                # TODO: better names for titles
                "Percentage of workers/students/unemployed",
                "Quantity of students who have used AI",
                "Quantity of people who have used AI (grouped by age)",
                BlankLine(),
                Separator("───x Recent unemployemnt data x───"),
                "Unemployment rates from 2020-2025",
                "Unemployment from 1971-2025 Quarterly",
                BlankLine(),
                Separator("───x Unemployemnt data from Industrial Revolutions x───"),
                "UK Unemployment Rates, 1760 to 1840 (First Industrial Revolution)",
                "UK Unemployment Rates, 1870 to 1914 (Second Industrial Revolution)",
                "UK Unemployment Rates, 1950 to 1970 (Third Industrial Revolution)",
                BlankLine(),
                BlankLine(),
                "Exit"], style=custom_style).ask()
        
        if choice == "Exit":
            time.sleep(0.5)
            print("...")
            time.sleep(0.5)
            print("System exited")
            print("...")
            sys.exit()
            
        return choice

def percentage(part, whole):
    if whole == 0:
        return 0.0
    else:
        return round((part/whole) * 100,1)

def wait():
    time.sleep(2)

# Three industrial revolution time periods
# 1 = 1760 to 1840
# 2 = 1870 to 1914
# 3 = 1950 to 1970

def parse_UNRTUKA_first(file):
    df = pd.read_csv(file)

    # Convert to datetime objects
    df["observation_date"] = pd.to_datetime(df["observation_date"], errors="coerce")

    # Filter while they are actual dates
    df_1760_to_1840 = df[(df["observation_date"] >= "1760-01-01")& (df["observation_date"] <= "1840-01-01")].copy()  # .copy() prevents SettingWithCopyWarning
    
    years_60_40 = df_1760_to_1840["observation_date"].dt.year.tolist()
    rates_60_40 = df_1760_to_1840["UNRTUKA"].tolist()
        
    # Format to dd/mm/yyyy at end
    df_1760_to_1840["observation_date"] = df_1760_to_1840["observation_date"].dt.strftime("%d/%m/%Y")

    #print(df_1760_to_1840)
    return df_1760_to_1840, years_60_40, rates_60_40

def parse_UNRTUKA_second(file):
    # Second Industrial Revolution: 1870 to 1914
    df = pd.read_csv(file)
    df["observation_date"] = pd.to_datetime(df["observation_date"], errors="coerce")
    
    # Filter dates between 1870 and 1914
    df_1870_to_1914 = df[(df["observation_date"] >= "1870-01-01") & (df["observation_date"] <= "1914-01-01")].copy()

    # Extract years and unemployment rates
    years_70_14 = df_1870_to_1914["observation_date"].dt.year.tolist()
    rates_70_14 = df_1870_to_1914["UNRTUKA"].tolist()

    # Format dates as dd/mm/yyyy after filtering
    df_1870_to_1914["observation_date"] = (df_1870_to_1914["observation_date"].dt.strftime("%d/%m/%Y"))

    return df_1870_to_1914, years_70_14, rates_70_14

def parse_UNRTUKA_third(file):
    df = pd.read_csv(file)
    df["observation_date"] = pd.to_datetime(df["observation_date"], errors="coerce")
    
    df_1950_to_1970 = df[(df["observation_date"] >= "1950-01-01") & (df["observation_date"] <= "1970-01-01")].copy()

    years_50_70 = df_1950_to_1970["observation_date"].dt.year.tolist()
    rates_50_70 = df_1950_to_1970["UNRTUKA"].tolist()

    df_1950_to_1970["observation_date"] = (df_1950_to_1970["observation_date"].dt.strftime("%d/%m/%Y"))

    #print(df_1950_to_1970)

    return df_1950_to_1970, years_50_70, rates_50_70

#-------------------------
# Main Program
#-------------------------

if __name__ == "__main__":
    
    # Load file paths with failsafe func to ensure files are present and in correct position
    files = failsafe()
    
    # Load survey data from data.csv
    df, consent_given, no_consent = to_df(files["data"], consent)
    
    # Separate respondents by employment status
    (df_full_time_employed, df_part_time_employed, df_self_employed, df_unemployed, df_students, de_retirees, pie_val) = employed_unemployed(df)

    #Calculate unemployemnt times
    df_unemployed_times = df_unemployed.time

    # Load unemployment stats
    (df_unemployment_anual, years, rates_anual, final_5_yr, final_5_rates) = parse_unemployed_csv_anual(files["annual"])
    (df_unemployment_quarterly, quarters, rates_quarterly,) = parse_unemployed_csv_quarterly(files["quarterly"])
    df_unemployment_monthly = (parse_unemployed_csv_monthly(files["monthly"]))

    # Load historical data
    (df_1760_to_1840, years_60_40, rates_60_40,) = parse_UNRTUKA_first(files["historical"])
    (df_1870_to_1914, years_70_14, rates_70_14,) = parse_UNRTUKA_second(files["historical"])
    (df_1950_to_1970, years_50_70, rates_50_70,) = parse_UNRTUKA_third(files["historical"])
   
    # Calculates Percentages for (un)employed stats
    if consent_given == 0:
        raise ValuEError(
            "Cannot calculate respondent percentages: "
        "no valid consent responses were recorded."
    )

    #-------------------------
    # Show Figures 
    #-------------------------
    
    # Decor
    print("┌───────────────────────────────────────────┐")
    print("│       AI & Automation Data Explorer       │")
    print("└───────────────────────────────────────────┘")
    
    choice = ask_question()
    
    if choice == "Percentage of workers/students/unemployed":
        # Fig1.png
        labels = ["Full time employed","Part time employed", "Self employed","Unemployed", "Students", "Retirees"]

        # Keep categories with at least one respondent
        filtered = [(label, value) for label, value in zip(labels, pie_val) if value > 0]

        # Separate labels & vals
        filtered_labels = [item[0] for item in filtered]
        filtered_values = [item[1] for item in filtered]
        
        plt.figure(figsize=(7, 7))
        plt.pie(filtered_values, labels=filtered_labels, autopct="%1.1f%%")
        plt.title("Employment status of respondents")
        plt.savefig("Data Analysis/Graphs/Fig1.png")
        plt.show()

        wait()
        choice = ask_question()
        
    elif choice == "Quantity of students who have used AI":
        # Quantity of all students that use AI
        students_used_AI  = (df_students[EVER_USED_AI] == "Yes").sum()
        print(f"Percentage of all students that use AI: {percentage(students_used_AI,len(df_students))}% out of {len(df_students)}")
        
        # Quantity of GCSE students that use AI
        GCSE_students     = df_students[df_students[HIGHEST_EDUCATION] == "GCSE/equivalent or below"]
        GCSE_AI           = GCSE_students[GCSE_students[EVER_USED_AI] == "Yes"]
        print(f"Percentage of students (with highest education at GCSE or below) that use AI: {percentage(len(GCSE_AI), len(GCSE_students))}%, from a total of {len(GCSE_students)}")
    
        # Quantity of A Level students that use AI
        AL_students       = df_students[df_students[HIGHEST_EDUCATION] == "A-level/equivalent"]
        AL_AI             = AL_students[AL_students[EVER_USED_AI] == "Yes"]
        print(f"Percentage of students (with highest education at A Level) that use AI: {percentage(len(AL_AI), len(AL_students))}%, from a total of {len(AL_students)}")
    
        # Quantity of Undergraduate degree students that use AI
        Under_students    = df_students[df_students[HIGHEST_EDUCATION] == "Undergraduate degree"]
        Under_AI          = Under_students[Under_students[EVER_USED_AI] == "Yes"]
        print(f"Percentage of students (with highest education at an Undergraduate degree) that use AI: {percentage(len(Under_AI), len(Under_students))}%, from a total of {len(Under_students)}")

         # Quantity of Postgraduate degree students that use AI
        Post_students     = df_students[df_students[HIGHEST_EDUCATION] == "Postgraduate degree"]
        Post_AI           = Post_students[Post_students[EVER_USED_AI] == "Yes"]
        print(f"Percentage of students (with highest education at a Postgraduate degree) that use AI: {percentage(len(Post_AI), len(Post_students))}%, from a total of {len(Post_students)}")
        
        wait()
        choice = ask_question()
    
    elif choice == "Quantity of people who have used AI (grouped by age)":
    
        # Under 18 that use AI
        U18               = df[df[AGE] == "Under 18"]
        U18_AI            = U18[U18[EVER_USED_AI] == "Yes"]
        if U18_AI !=  0:
            percentage_U18    = percentage(len(U18_AI),len(U18))
            U18_Daily         = U18[U18[FREQUENCY_USE] == "Daily"]
            U18_Daily_percent = percentage(len(U18_Daily) / len(U18))
            print(f"Percentage of under 18s that have used AI: {percentage_U18}%, from a total of {len(U18)} with {U18_Daily_percent}% using AI daily")
        else:
            print("Percentage of under 18s that have used AI: 0%")
        
        # 18-24 that use AI
        _18_24            = df[df[AGE] == "18–24"]
        _18_24_AI         = _18_24[_18_24[EVER_USED_AI] == "Yes"]
        if _18_24_AI != 0:
            percentage_18_24  = percentage(len(_18_24_AI), len(_18_24))
            _18_24_Daily      = _18_24[_18_24[FREQUENCY_USE] == "Daily"]
            _18_24_Daily_percent  = percentage(len(_18_24_Daily),len(_18_24))
            print(f"Percentage of people aged 18 to 24 that have used AI: {percentage_18_24}%, from a total of {len(_18_24)} with {_18_24_Daily_percent}% using AI daily")
        else:
            print("Percentage of people aged 18 to 24 that have used AI: 0%")
            
        # 25-34
        _25_34            = df[df[AGE] == "25–34"]
        _25_34_AI         = _25_34[_25_34[EVER_USED_AI] == "Yes"]
        if _25_34_AI != 0:
            percentage_25_34  = percentage(len(_25_34_AI), len(_25_34))
            _25_34_Daily      = _25_34[_25_34[FREQUENCY_USE] == "Daily"]
            _25_34_Daily_percent  = percentage(len(_25_34_Daily), len(_25_34))
            print(f"Percentage of people aged 25 to 34 that have used AI: {percentage_25_34}%, from a total of {len(_25_34)} with {_25_34_Daily_percent}% using AI daily")
        
        wait()
        choice = ask_question()
        
    elif choice == "Unemployment rates from 2020-2025":
        # Fig2.png
        plt.figure()
        plt.plot(final_5_yr, final_5_rates, marker="o")
        plt.title("Unemployment rates from 2020-2025")
        plt.savefig("Data Analysis/Graphs/Fig2.png", dpi=300, bbox_inches="tight")
        plt.show()
        
        wait()
        choice = ask_question()

    elif choice == "Unemployment from 1971-2025 Quarterly":
        # Fig3.png
        plt.figure(figsize=(12, 6))
        plt.plot(quarters, rates_quarterly)
        plt.title("Unemployment from 1971-2025 Quarterly")
        plt.xlabel("Year")
        plt.ylabel("Unemployment rate (%)")
        plt.xticks(range(0, len(quarters), 20), quarters[::20], rotation=45) # Show label every 5 years
        plt.tight_layout()
        plt.savefig("Data Analysis/Graphs/Fig3.png", dpi=300, bbox_inches="tight")
        plt.show()
        
        wait()
        choice = ask_question()
        
    elif choice == "UK Unemployment Rates, 1760 to 1840 (First Industrial Revolution)":
        # Fig4a.png
        plt.figure(figsize=(12, 6))
        plt.plot(years_60_40, rates_60_40)
        plt.title("UK Unemployment Rates, 1760-1840 (First Industrial Revolution)")
        plt.xlabel("Year")
        plt.ylabel("Unemployment rate (%)")
        plt.xticks(years_60_40[::4], rotation=45)
        plt.tight_layout()
        plt.savefig("Data Analysis/Graphs/Fig4a.png", dpi=300)
        plt.show()
        
        wait()
        choice = ask_question()
        

    elif choice == "UK Unemployment Rates, 1870 to 1914 (Second Industrial Revolution)":
        # Fig4b.png
        plt.figure(figsize=(12, 6))
        plt.plot(years_70_14, rates_70_14, marker="o")
        plt.title("UK Unemployment Rates, 1870-1914 (Second Industrial Revolution)")
        plt.xlabel("Year")
        plt.ylabel("Unemployment rate (%)")
        plt.xticks(years_70_14[::2], rotation=45)
        plt.tight_layout()
        plt.savefig("Data Analysis/Graphs/Fig4b.png", dpi=300, bbox_inches="tight")
        plt.show()
        
        wait()
        choice = ask_question()
        
    elif choice == "UK Unemployment Rates, 1950 to 1970 (Third Industrial Revolution)":
        # Fig4c.png
        plt.figure(figsize=(12, 6))
        plt.plot(years_50_70, rates_50_70, marker="o")
        plt.title("UK Unemployment Rates, 1950-1970 (Third Industrial Revolution)")
        plt.xlabel("Year")
        plt.ylabel("Unemployment rate (%)")
        plt.xticks(years_50_70[::2], rotation=45)
        plt.tight_layout()
        plt.savefig("Data Analysis/Graphs/Fig4c.png", dpi=300, bbox_inches="tight")
        plt.show()
        
        wait()
        choice = ask_question()

    # avg unemployemt period
    plt.figure(figsize=(12,6))




# Note:
#  As this EPQ is intended for a non-specialist audience, I have included detailed comments throughout the code. 
#  These explain the purpose of each section, the reasoning behind key decisions, and how the different 
#  components of the program work. This is intended to make the implementation understandable to someone without specialist
#  programming knowledge and to demonstrate my understanding of the code and the development process.

#  This note is included because leaving a lot of comments can indicate that the program has been 'vibe-coded',
#  meaning it has been produced by an LLM/AI
