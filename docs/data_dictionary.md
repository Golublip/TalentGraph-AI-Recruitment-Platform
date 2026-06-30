# TalentGraph AI — Data Dictionary

This document describes the structure of candidate records used in the TalentGraph AI candidate discover and ranking system.

---

## 1. Candidate Base Record

| Field Name | Data Type | Required | Constraints | Description |
| :--- | :--- | :--- | :--- | :--- |
| `candidate_id` | String | Yes | Pattern: `^CAND_[0-9]{7}$` | Unique identifier for the candidate. E.g. `CAND_0000001` |
| `profile` | Object | Yes | Nested object | Candidate's summary and current professional details. |
| `career_history` | Array | Yes | 1 to 10 items | List of past and current employment records. |
| `education` | Array | Yes | 0 to 5 items | List of academic degrees. |
| `skills` | Array | Yes | 0+ items | List of technical and soft skills. |
| `certifications` | Array | No | 0+ items | Professional certifications. |
| `languages` | Array | No | 0+ items | Languages spoken by the candidate. |
| `redrob_signals` | Object | Yes | Nested object | Platform interaction, activity, and engagement signals. |

---

## 2. Profile Details (`profile`)

| Field Name | Data Type | Required | Constraints | Description |
| :--- | :--- | :--- | :--- | :--- |
| `anonymized_name` | String | Yes | Non-empty | Anonymized full name of the candidate. |
| `headline` | String | Yes | Non-empty | Professional headline (e.g. "Senior ML Engineer \| PyTorch \| RAG"). |
| `summary` | String | Yes | Non-empty | Professional summary explaining experience and career goals. |
| `location` | String | Yes | Non-empty | City, region/state. |
| `country` | String | Yes | Non-empty | Country of residence. |
| `years_of_experience`| Number | Yes | Range: `[0.0, 50.0]` | Total years of professional experience. |
| `current_title` | String | Yes | Non-empty | Candidate's current job title. |
| `current_company` | String | Yes | Non-empty | Candidate's current employer. |
| `current_company_size`| String | Yes | Enum: `1-10`, `11-50`, `51-200`, `201-500`, `501-1000`, `1001-5000`, `5001-10000`, `10001+` | Number of employees in the current company. |
| `current_industry` | String | Yes | Non-empty | Candidate's current industry vertical. |

---

## 3. Career History (`career_history` array items)

| Field Name | Data Type | Required | Constraints | Description |
| :--- | :--- | :--- | :--- | :--- |
| `company` | String | Yes | Non-empty | Name of the employing company. |
| `title` | String | Yes | Non-empty | Job title for the role. |
| `start_date` | String | Yes | ISO Date: `YYYY-MM-DD` | Employment start date. |
| `end_date` | String | Yes | ISO Date or `null` | Employment end date. If `null`, candidate is currently employed here. |
| `duration_months` | Integer | Yes | Range: `[0, 600]` | Calculated duration of employment in months. |
| `is_current` | Boolean | Yes | `true` or `false` | Indicates if this is the candidate's current role. |
| `industry` | String | Yes | Non-empty | Industry vertical of the company. |
| `company_size` | String | Yes | Enum: Same as `current_company_size` | Size of the company. |
| `description` | String | Yes | Non-empty | Detailed description of roles, responsibilities, and achievements. |

---

## 4. Education Details (`education` array items)

| Field Name | Data Type | Required | Constraints | Description |
| :--- | :--- | :--- | :--- | :--- |
| `institution` | String | Yes | Non-empty | Name of the academic institution. |
| `degree` | String | Yes | Non-empty | Degree earned (e.g. B.Tech, M.S., Ph.D.). |
| `field_of_study` | String | Yes | Non-empty | Field of study (e.g. Computer Science, Mechanical Eng). |
| `start_year` | Integer | Yes | Range: `[1970, 2030]` | Year the study started. |
| `end_year` | Integer | Yes | Range: `[1970, 2035]` | Year the study ended. |
| `grade` | String | No | Nullable | GPA, marks percentage, or class description. |
| `tier` | String | No | Enum: `tier_1`, `tier_2`, `tier_3`, `tier_4`, `unknown` | Internal tier representing institutional prestige. |

---

## 5. Skills Inventory (`skills` array items)

| Field Name | Data Type | Required | Constraints | Description |
| :--- | :--- | :--- | :--- | :--- |
| `name` | String | Yes | Non-empty | Name of the skill (e.g. PyTorch, SQL). |
| `proficiency` | String | Yes | Enum: `beginner`, `intermediate`, `advanced`, `expert` | Stated proficiency level. |
| `endorsements` | Integer | Yes | Range: `>= 0` | Number of endorsements received from peers. |
| `duration_months` | Integer | No | Range: `>= 0` | Stated duration the candidate has used this skill. |

---

## 6. Redrob Behavioral Signals (`redrob_signals`)

These metrics represent active behavioral signals tracked by the Redrob platform:

| Field Name | Data Type | Required | Constraints | Description |
| :--- | :--- | :--- | :--- | :--- |
| `profile_completeness_score` | Number | Yes | Range: `[0.0, 100.0]` | Completeness percentage of the profile. |
| `signup_date` | String | Yes | ISO Date: `YYYY-MM-DD` | Date the candidate joined the platform. |
| `last_active_date` | String | Yes | ISO Date: `YYYY-MM-DD` | Date of the candidate's last login. |
| `open_to_work_flag` | Boolean | Yes | `true` or `false` | Indicates if the candidate is actively seeking roles. |
| `profile_views_received_30d` | Integer | Yes | Range: `>= 0` | Number of recruiter views in the last 30 days. |
| `applications_submitted_30d` | Integer | Yes | Range: `>= 0` | Number of job applications submitted in the last 30 days. |
| `recruiter_response_rate` | Number | Yes | Range: `[0.0, 1.0]` | Percentage of recruiter messages replied to. |
| `avg_response_time_hours` | Number | Yes | Range: `>= 0` | Average time taken to reply to a recruiter message. |
| `skill_assessment_scores` | Dict | Yes | Keys: skill name, Values: `[0.0, 100.0]` | Scores earned on verified platform assessments. |
| `connection_count` | Integer | Yes | Range: `>= 0` | Number of professional connections on Redrob. |
| `endorsements_received` | Integer | Yes | Range: `>= 0` | Total number of skill endorsements received. |
| `notice_period_days` | Integer | Yes | Range: `[0, 180]` | Candidate's notice period in days. |
| `expected_salary_range_inr_lpa` | Object | Yes | Keys: `min`, `max` | Expected salary in INR Lakhs Per Annum (LPA). |
| `preferred_work_mode` | String | Yes | Enum: `remote`, `hybrid`, `onsite`, `flexible` | Candidate's preferred work mode. |
| `willing_to_relocate` | Boolean | Yes | `true` or `false` | Indicates if the candidate is willing to relocate. |
| `github_activity_score` | Number | Yes | Range: `[-1.0, 100.0]` | Score based on GitHub contributions. `-1` if no GitHub linked. |
| `search_appearance_30d` | Integer | Yes | Range: `>= 0` | Times the candidate appeared in recruiter searches. |
| `saved_by_recruiters_30d` | Integer | Yes | Range: `>= 0` | Times recruiters bookmarked this candidate in 30 days. |
| `interview_completion_rate` | Number | Yes | Range: `[0.0, 1.0]` | Fraction of scheduled interviews attended. |
| `offer_acceptance_rate` | Number | Yes | Range: `[-1.0, 1.0]` | Stated rate of accepting job offers. `-1` if no history. |
| `verified_email` | Boolean | Yes | `true` or `false` | Stated email verification status. |
| `verified_phone` | Boolean | Yes | `true` or `false` | Stated phone verification status. |
| `linkedin_connected` | Boolean | Yes | `true` or `false` | Stated LinkedIn account connection status. |
