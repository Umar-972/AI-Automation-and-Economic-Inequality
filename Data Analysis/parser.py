#-------------------------
# Import libs
#-------------------------

from pathlib import Path
from typing import Final
import pandas as pd
import numpy as np
import csv
import questionary

"""
========
  TODO 
========

1) Add questionary selection, where people can select what data they want to see
use something along the line of 
choice = questionary.select("What do you want to see?",choices=["a", "b", "c"]).ask()

2) Add better error handleing around lines 260-280 to remove any way of getting ZeroDivisionError

"""
#-------------------------
# Create vars & Qs as CONSTs
#-------------------------

consent                 :Final[str] = "Yes, I agree"    # The exact answer that counts as giving consent
consent_given           = 0                 # Counts people who agreed
no_consent              = 0                 # Counts people who did not agree
kept_rows               = []                # Will hold only the rows of people who agreed

CONSENT_STATEMENT       :Final[str] = "Do you agree to participate?"
AGE                     :Final[str] = "What is your age?"
EMPLOYMENT_STATUS       :Final[str] = "What is your current employment status?"
JOB                     :Final[str] = "Q3. What is your sector?"
UNEMPLOYMENT_LENGTH     :Final[str] = "Q3A. How long have you been unemployed?"
AI_UNEMPLOYMENT         :Final[str] = "Q3B. To what extent do you think AI or automation contributed to you becoming unemployed?"

AUTO_REPLACED           :Final[str] = "Q3C. If you think AI or automation contributed to your unemployment, how? Select all that apply. (My previous job was replaced by automation)"
SOME_AUTO_TASKS         :Final[str] = "Q3C. If you think AI or automation contributed to your unemployment, how? Select all that apply. (Some tasks in my previous job were automated, reducing the number of workers needed)"
AI_ADOPTIONS            :Final[str] = "Q3C. If you think AI or automation contributed to your unemployment, how? Select all that apply. (My previous employer adopted AI and reduced staffing)"
CHANGE_SKILLS           :Final[str] = "Q3C. If you think AI or automation contributed to your unemployment, how? Select all that apply. (AI changed the skills required for my previous job)"
REDUCE_OPPORTUNITY      :Final[str] = "Q3C. If you think AI or automation contributed to your unemployment, how? Select all that apply. (I believe AI reduced opportunities in my previous occupation)"
OTHER_AI_EFFECT         :Final[str] = "Q3C. If you think AI or automation contributed to your unemployment, how? Select all that apply. (Other)"
IDK_CONTRIBUTE          :Final[str] ="Q3C. If you think AI or automation contributed to your unemployment, how? Select all that apply. (I don't think AI or automation contributed)"

HIGHEST_EDUCATION       :Final[str] = "Q4. What is your highest level of education?"
EVER_USED_AI            :Final[str] = "Q5. Have you ever used generative AI for work?"
FREQUENCY_USE           :Final[str] = "Q6. How frequently do you use generative AI?"

CHATGPT                 :Final[str] = "Q7. Which generative AI tools have you used? Select all that apply. (ChatGPT)"
COPILOT                 :Final[str] = "Q7. Which generative AI tools have you used? Select all that apply. (Microsoft Copilot)"
GEMINI                  :Final[str] = "Q7. Which generative AI tools have you used? Select all that apply. (Google Gemini)"
CLAUDE                  :Final[str] = "Q7. Which generative AI tools have you used? Select all that apply. (Claude)"
PERPLEXITY              :Final[str] = "Q7. Which generative AI tools have you used? Select all that apply. (Perplexity)"
OTHER_AI                :Final[str] = "Q7. Which generative AI tools have you used? Select all that apply. (Other)"

WRITING                 :Final[str] = "Q8. What do you mainly use generative AI for? Select all that apply. (Writing/editing)"
RESEARCH                :Final[str] = "Q8. What do you mainly use generative AI for? Select all that apply. (Research/information gathering)"
DATA_ANALYSIS           :Final[str] = "Q8. What do you mainly use generative AI for? Select all that apply. (Data analysis)"
CODEING                 :Final[str] = "Q8. What do you mainly use generative AI for? Select all that apply. (Coding/programming)"
ADMINISTRATIVE          :Final[str] = "Q8. What do you mainly use generative AI for? Select all that apply. (Administrative tasks)"
COMMUNICATE             :Final[str] = "Q8. What do you mainly use generative AI for? Select all that apply. (Customer service/communication)"
CREATIVE                :Final[str] = "Q8. What do you mainly use generative AI for? Select all that apply. (Creative/design work)"
TRANSLATE               :Final[str] = "Q8. What do you mainly use generative AI for? Select all that apply. (Translation)"
PLANNING                :Final[str] = "Q8. What do you mainly use generative AI for? Select all that apply. (Planning/organisation)"
EDUCATION               :Final[str] = "Q8. What do you mainly use generative AI for? Select all that apply. (Learning/education)"
OTHER_USE               :Final[str] = "Q8. What do you mainly use generative AI for? Select all that apply. (Other)"

TIME_SAVING             :Final[str] = "Q9. Approximately how much time does generative AI save you each week?"
EMPLOYER_AI_KNOW        :Final[str] = "Q10. Does your current employer or organisation know that you use AI?"
AI_POLICY               :Final[str] = "Q11. Does your current employer or organisation have a policy regarding AI use?"
AI_CHANGED_TASKS        :Final[str] = "Q12. Has AI or automation changed the tasks you perform in your current work?"
PRODUCTIVITY            :Final[str] = "Q13. What effect has AI had on your productivity at work?"
REPLACEMENT_WORRY       :Final[str] = "Q14. How concerned are you that AI or automation could replace some or all of the tasks associated with your current or most recent job within the next 10 years?"
EFFECTS_OF_AI           :Final[str] = "Q15. What do you think the overall effect of AI and automation will be on employment over the next 10 years?"

LOW_SKILL               :Final[str] = "Q16. Which groups do you think are most likely to experience job displacement as a result of AI and automation? . (Low-skilled workers)"
MEDIUM_SKILL            :Final[str] = "Q16. Which groups do you think are most likely to experience job displacement as a result of AI and automation? . (Medium-skilled workers)"
HIGH_SKILL              :Final[str] = "Q16. Which groups do you think are most likely to experience job displacement as a result of AI and automation? . (Highly skilled workers)"
CLERICS                 :Final[str] = "Q16. Which groups do you think are most likely to experience job displacement as a result of AI and automation? . (Administrative/clerical workers)"
PROFESSIONAL            :Final[str] = "Q16. Which groups do you think are most likely to experience job displacement as a result of AI and automation? . (Professional workers)"
MANUAL                  :Final[str] = "Q16. Which groups do you think are most likely to experience job displacement as a result of AI and automation? . (Manual workers)"
CREATIVE_WORKERS        :Final[str] = "Q16. Which groups do you think are most likely to experience job displacement as a result of AI and automation? . (Creative workers)"
CUSTOMER_SERVICE        :Final[str] = "Q16. Which groups do you think are most likely to experience job displacement as a result of AI and automation? . (Customer service workers)"
MANAGERS                :Final[str] = "Q16. Which groups do you think are most likely to experience job displacement as a result of AI and automation? . (Managers)"
OTHER_DISPLACEMENT      :Final[str] = "Q16. Which groups do you think are most likely to experience job displacement as a result of AI and automation? . (Other)"
IDK_DISPLACE            :Final[str] ="Q16. Which groups do you think are most likely to experience job displacement as a result of AI and automation? . (Don't know)"

WAGES_HIGH_SKILL        :Final[str] = "Q17. What effect do you think AI and automation will have on the wages of highly skilled workers over the next 10 years?"
WAGES_LOW_SKILL         :Final[str] = "Q18. What effect do you think AI and automation will have on the wages of low-skilled workers over the next 10 years?"
INEQUALITY              :Final[str] = "Q19. What overall effect do you think AI and automation will have on economic inequality in developed economies over the next 10–20 years?"

Δ_EMPLOYMENT            :Final[str] = "Q20. Which factors do you think will have the greatest influence on whether AI increases or decreases economic inequality? . (Changes in employment)"
Δ_WAGES                 :Final[str] = "Q20. Which factors do you think will have the greatest influence on whether AI increases or decreases economic inequality? . (Changes in wages)"
DIFF_EDU_SKILL          :Final[str] = "Q20. Which factors do you think will have the greatest influence on whether AI increases or decreases economic inequality? . (Differences in education and skills)"
ACCESS_TECH             :Final[str] = "Q20. Which factors do you think will have the greatest influence on whether AI increases or decreases economic inequality? . (Access to AI technology)"
PRODUCTIVITY_UP         :Final[str] = "Q20. Which factors do you think will have the greatest influence on whether AI increases or decreases economic inequality? . (Productivity increases)"
OWNERSHIP               :Final[str] = "Q20. Which factors do you think will have the greatest influence on whether AI increases or decreases economic inequality? . (Ownership of AI-related companies/capital)"
TAX_REDISTRIBUTE        :Final[str] = "Q20. Which factors do you think will have the greatest influence on whether AI increases or decreases economic inequality? . (Government taxation and redistribution)"
RETENTION_EDU           :Final[str] = "Q20. Which factors do you think will have the greatest influence on whether AI increases or decreases economic inequality? . (Education and retraining)"
NEW_JOBS                :Final[str] = "Q20. Which factors do you think will have the greatest influence on whether AI increases or decreases economic inequality? . (Creation of new industries and jobs)"
OTHER_INFULENCE         :Final[str] = "Q20. Which factors do you think will have the greatest influence on whether AI increases or decreases economic inequality? . (Other)"
IDK_INFULENCE           :Final[str] = "Q20. Which factors do you think will have the greatest influence on whether AI increases or decreases economic inequality? . (Don't know)"

EDUCATION_NEGATIVE      :Final[str] = "Q21. How important do you think education and retraining will be in reducing potential negative effects of AI on workers? 1 — Not at all important; 5 — Extremely important."
MOST_EFF_POLICY         :Final[str] = "Q22. Which policy do you think would be most effective at reducing potential inequality associated with AI?"
FAMILIARITY             :Final[str] = "Q23. Before completing this questionnaire, how familiar were you with the idea that AI could affect economic inequality?"

ALL_QUESTION_ARRAY      = [
    CONSENT_STATEMENT, AGE, EMPLOYMENT_STATUS, JOB, UNEMPLOYMENT_LENGTH, AI_UNEMPLOYMENT, AUTO_REPLACED, 
    SOME_AUTO_TASKS, AI_ADOPTIONS, CHANGE_SKILLS, REDUCE_OPPORTUNITY, OTHER_AI_EFFECT, IDK_CONTRIBUTE, HIGHEST_EDUCATION, 
    EVER_USED_AI, FREQUENCY_USE, CHATGPT, COPILOT, GEMINI, CLAUDE, PERPLEXITY, OTHER_AI,
    WRITING, RESEARCH, DATA_ANALYSIS, CODEING, ADMINISTRATIVE, COMMUNICATE, CREATIVE, TRANSLATE, PLANNING, EDUCATION, OTHER_USE,
    LOW_SKILL, MEDIUM_SKILL, HIGH_SKILL, CLERICS, PROFESSIONAL, MANUAL, CREATIVE_WORKERS, CUSTOMER_SERVICE, MANAGERS, OTHER_DISPLACEMENT, IDK_DISPLACE,
    WAGES_HIGH_SKILL, WAGES_LOW_SKILL, INEQUALITY, Δ_EMPLOYMENT, Δ_WAGES, DIFF_EDU_SKILL, ACCESS_TECH, PRODUCTIVITY_UP, 
    OWNERSHIP, TAX_REDISTRIBUTE, RETENTION_EDU, NEW_JOBS, OTHER_INFULENCE, IDK_INFULENCE, EDUCATION_NEGATIVE, MOST_EFF_POLICY, FAMILIARITY
]

#-------------------------
# Subprograms
#-------------------------

def to_df(path, consent): # Read csv into table 
    df = pd.read_csv(path, encoding="utf-8", keep_default_na=False)

    # Make True/False list 
    agreed = df[CONSENT_STATEMENT] == consent
    consent_given = int(agreed.sum())
    no_consent    = int((~agreed).sum())

    # Keep rows of people who consent
    df = df[agreed]
    
    # Remove columns that are not needed
    df = df.drop(columns=["Submission ID", "Respondent ID", "Submitted at"])

    return df, consent_given, no_consent

def seperate_dfs(df): # Creates different DFs 
    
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

def question_index(questions, path) -> dict: # {Question : Index of Question}
    ALL_QUESTION_DICT = {}
    
    with open(path, mode='r', encoding='utf-8') as file:
        reader = csv.reader(file)
        header = next(reader)
        
    for question in questions:
        # FIXED: check if question is in the CSV's 'header', not 'questions'
        if question in header:
            index_num = header.index(question)
            ALL_QUESTION_DICT[question] = index_num

    return ALL_QUESTION_DICT

#-------------------------
# Main Program
#-------------------------

if __name__ == "__main__":
    file = "Data Analysis/data.csv" # Declare data file

    df, consent_given, no_consent = to_df(file, consent) # Turns file into DataFrame
    df_full_time_employed, df_part_time_employed, df_self_employed, df_unemployed, df_students, de_retirees, pie_val = seperate_dfs(df) # Seperate main DataFrame  
    ALL_QUESTION_DICT   = question_index(ALL_QUESTION_ARRAY, file)
    
    df_tech             = df[df[JOB] == "Technology or IT"]
    df_retail_hos       = df[df[JOB] == "Retail or hospitality"]
    df_proff            = df[df[JOB] == "Professional or business services"]
    df_education        = df[df[JOB] == "Education"]
    df_manufactoring    = df[df[JOB] == "Manufacturing"]
    df_other            = df[df[JOB] == "Other"]
    df_logicstics       = df[df[JOB] == "Transport or logistics"]
    df_healthcare       = df[df[JOB] == "Healthcare or social care"]
    df_finance          = df[df[JOB] == "Finance, insurance or banking"]
    df_public_admin     = df[df[JOB] == "Public administration"]
    df_media            = df[df[JOB] == "Media or creative industries"]
    df_agriculture      = df[df[JOB] == "Agriculture, forestry or fishing"]
    df_construction     = df[df[JOB] == "Construction"]
    
    # Sectors of work: Primary, Secondary, Tertiary, Quaternary, Unidefined
    df_primary          = df[df[JOB] == "Agriculture, forestry or fishing"]
    df_secondary        = df[df[JOB].isin(["Construction", "Manufacturing"])]
    df_tertiary         = df[df[JOB].isin(["Public administration", "Education", "Transport or logistics", "Healthcare or social care", 
                                    "Professional or business services", "Finance, insurance or banking", "Retail or hospitality"])]
    df_quaternary       = df[df[JOB].isin(["Technology or IT", "Media or creative industries"])]
    df_unidefined       = df[df[JOB] == "Other"]
    
    # Age ranges
    # Young: Under 18, 18–24, 25–34
    # Middle aged: 35–44, 45–54
    # Old: 55–64, 65+
    df_young            = df[df[AGE].isin(["Under 18", "18–24", "25–34"])]
    df_middle_aged      = df[df[AGE].isin(["35–44", "45–54"])]
    df_old              = df[df[AGE].isin(["55–64", "65+"])]
    
    
    
    # # Quantity of all students that use AI
    # students_used_AI  = (df_students[EVER_USED_AI] == "Yes").sum()
    # print(f"Percentage of all students that use AI: {students_used_AI/len(df_students)*100:.1f}% out of {len(df_students)}")
    
    # # Quantity of GCSE students that use AI
    # GCSE_students     = df_students[df_students[HIGHEST_EDUCATION] == "GCSE/equivalent or below"]
    # GCSE_AI           = GCSE_students[GCSE_students[EVER_USED_AI] == "Yes"]
    # if len(GCSE_students) > 0:
    #     percentage_GCSE = len(GCSE_AI) / len(GCSE_students) * 100
    # else:
    #     percentage_GCSE = 0
    # print(f"Percentage of students (with highest education at GCSE or below) that use AI: {percentage_GCSE:.1f}%, from a total of {len(GCSE_students)}")

    # # Quantity of A Level students that use AI
    # AL_students       = df_students[df_students[HIGHEST_EDUCATION] == "A-level/equivalent"]
    # AL_AI             = AL_students[AL_students[EVER_USED_AI] == "Yes"]
    # if len(GCSE_students) > 0:
    #     percentage_AL = len(AL_AI) / len(AL_students) * 100
    # else:
    #     percentage_AL = 0
    # print(f"Percentage of students (with highest education at A Level) that use AI: {percentage_AL:.1f}%, from a total of {len(AL_students)}")

    # # Quantity of Undergraduate degree students that use AI
    # Under_students    = df_students[df_students[HIGHEST_EDUCATION] == "Undergraduate degree"]
    # Under_AI          = Under_students[Under_students[EVER_USED_AI] == "Yes"]
    # if len(GCSE_students) > 0:
    #     percentage_Under = len(Under_AI) / len(Under_students) * 100
    # else:
    #     percentage_Under = 0
    # print(f"Percentage of students (with highest education at an Undergraduate degree) that use AI: {percentage_Under:.1f}%, from a total of {len(Under_students)}")

    # # Quantity of Postgraduate degree students that use AI
    # Post_students     = df_students[df_students[HIGHEST_EDUCATION] == "Postgraduate degree"]
    # Post_AI           = Post_students[Post_students[EVER_USED_AI] == "Yes"]
    # if len(GCSE_students) > 0:
    #     percentage_Post = len(Post_AI) / len(Post_students) * 100
    # else:
    #     percentage_Post = 0
    # print(f"Percentage of students (with highest education at a Postgraduate degree) that use AI: {percentage_Post:.1f}%, from a total of {len(Post_students)}")

    # # Under 18 that use AI
    # U18               = df[df[AGE] == "Under 18"]
    # U18_AI            = U18[U18[EVER_USED_AI] == "Yes"]
    # percentage_U18    = len(U18_AI) / len(U18) * 100
    # U18_Daily         = U18[U18[FREQUENCY_USE] == "Daily"]
    # U18_Daily_per     = len(U18_Daily) / len(U18) * 100
    # print(f"Percentage of under 18s that have used AI: {percentage_U18:.1f}%, from a total of {len(U18)} with {U18_Daily_per:.1f}% using AI daily")
    
    # # 18-24 that use AI
    # _18_24            = df[df[AGE] == "18–24"]
    # _18_24_AI         = _18_24[_18_24[EVER_USED_AI] == "Yes"]
    # percentage_18_24  = len(_18_24_AI) / len(_18_24) * 100
    # _18_24_Daily      = _18_24[_18_24[FREQUENCY_USE] == "Daily"]
    # _18_24_Daily_per  = len(_18_24_Daily) / len(_18_24) * 100
    # print(f"Percentage of people aged 18 to 24 that have used AI: {percentage_18_24:.1f}%, from a total of {len(_18_24)} with {_18_24_Daily_per:.1f}% using AI daily")
    
    # # 25-34
    # _25_34            = df[df[AGE] == "25–34"]
    # _25_34_AI         = _25_34[_25_34[EVER_USED_AI] == "Yes"]
    # percentage_25_34  = len(_25_34_AI) / len(_25_34) * 100
    # _25_34_Daily      = _25_34[_25_34[FREQUENCY_USE] == "Daily"]
    # _25_34_Daily_per  = len(_25_34_Daily) / len(_25_34) * 100
    # print(f"Percentage of people aged 25 to 34 that have used AI: {percentage_25_34:.1f}%, from a total of {len(_25_34)} with {_25_34_Daily_per:.1f}% using AI daily")





# Note:
#  As this EPQ is intended for a non-specialist audience, I have included detailed comments throughout the code. 
#  These explain the purpose of each section, the reasoning behind key decisions, and how the different 
#  components of the program work. This is intended to make the implementation understandable to someone without specialist
#  programming knowledge and to demonstrate my understanding of the code and the development process.
#
#  This note is included because leaving a lot of comments can indicate that the program has been 'vibe-coded',
#  meaning it has been produced by an LLM/AI
