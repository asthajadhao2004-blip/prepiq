# 🎯 PrepIQ

**Intelligent Scoring and Adaptive Practice for Data Science Mock Interviews**

PrepIQ is an AI-powered interview coach for students. It scores free-text interview answers with NLP, shows which key points were missed, finds weak topics, and recommends what to practice next.

**Live demo:** https://prepiq-hsx6s5kpzht7ybsgaiu6ch.streamlit.app
**Built for:** Imarticus Learning Data Science Project Competition, Dec 2026
**Author:** Astha Jadhao

---

## 1. Problem statement

Students preparing for data science interviews rarely get objective feedback. They cannot easily tell whether an answer is good, which concepts they missed, or which topic to study next. Mock interviews with a person do not scale, and generic chatbots give feedback that is not measured or validated.

## 2. Solution overview

PrepIQ lets a student answer interview questions by typing or speaking. A trained model scores each answer from 1 to 5, the app lists missing key points, and a recommender picks the next question from the student's weakest topic at a suitable difficulty. Progress is tracked per user, so every student sees only their own scores.

## 3. Screenshots

| Landing page | Answer feedback |
|---|---|
| ![Landing](assets/landing.png) | ![Feedback](assets/feedback.png) |

| Dashboard | Performance report |
|---|---|
| ![Dashboard](assets/dashboard.png) | ![Report](assets/report.png) |

## 4. Features

| Section | What it does |
|---|---|
| AI Mock Interview | Typed or spoken answers, 1 to 5 score, missing key points, model answer |
| Voice mode | Speech to text, speaking pace (words per minute), filler-word count, question read aloud |
| HR Practice | Behavioral questions with a STAR (Situation, Task, Action, Result) structure check |
| Aptitude and Reasoning | Quantitative, logical, verbal and data interpretation MCQs with explanations and timing |
| Coding Practice | Python problems with automatic test cases (local use only, see Security) |
| Resume Analyzer | Skill match against a target role, section checks, optional job description similarity |
| Job Role Preparation | Readiness per role, based on the student's own scores |
| Learning Roadmap | 7-day plan that puts the weakest skills first |
| Performance Reports | Score by section and by topic, strong and weak topics, most-missed concepts, CSV download |
| Achievements and Daily Challenge | Badges, streaks and points computed from real activity |
| Practice Together | Create a room with a code, share questions, compare answers, live leaderboard |
| Accounts | Sign up and log in, with separate progress for each user |

## 5. Dataset

| Item | Details |
|---|---|
| Question bank | [N] questions across Python, SQL, Statistics, Machine Learning and HR, each with topic, difficulty, reference answer and key points (`data/questions.csv`) |
| Aptitude bank | [N] MCQs in 4 categories (`data/aptitude.csv`) |
| Student answers | [N] answers collected from [N] contributors using a Google Form (`data/answers.csv`) |
| Labels | Each answer scored 1 to 5 by [N] raters using a rubric (correctness, completeness, clarity) |
| Label agreement | Quadratic weighted kappa = [value] |
| Privacy | All answers are anonymized, with no names or personal data |

**Scoring rubric**

| Score | Meaning |
|---|---|
| 5 | Correct, complete, clear |
| 4 | Correct with a minor gap |
| 3 | Partly correct or missing important points |
| 2 | Mostly incorrect or very vague |
| 1 | Wrong, irrelevant or blank |

## 6. Methodology

1. **Collect and label** answers, then compute rater agreement.
2. **Clean and explore** the data: score distribution, answer length vs score, average score by topic.
3. **Split** into train and test sets (80/20, `random_state=42`) and keep the test set untouched until the end.
4. **Feature engineering** for each answer:
   - Semantic similarity to the reference answer (cosine similarity of `all-MiniLM-L6-v2` sentence embeddings)
   - Answer length (word count)
   - Key-point coverage (share of expected key points found in the answer)
5. **Model comparison:** mean baseline, Ridge regression, Gradient Boosting.
6. **Evaluation:** MAE, RMSE and Spearman correlation.
7. **Error analysis:** where the model is most wrong (short answers, paraphrases, fluent but wrong answers).
8. **Adaptive recommender:** picks the topic with the lowest average score, then a question one difficulty level matched to the current score (below 2.5 Easy, below 3.5 Medium, otherwise Hard).

## 7. Results

| Model | MAE | RMSE | Spearman |
|---|---|---|---|
| Baseline (predict mean) | [ ] | [ ] | n/a |
| Ridge regression | [ ] | [ ] | [ ] |
| Gradient Boosting | [ ] | [ ] | [ ] |

**Best model:** [name], chosen for [accuracy, speed and simplicity].
**Most important features:** [e.g. semantic similarity, key-point coverage].
**Adaptive vs random question selection:** [result of simulation, if done].

## 8. Key findings

- [Finding 1, for example: semantic similarity was the strongest signal]
- [Finding 2, for example: model errors were highest on very short answers]
- [Finding 3, for example: scores differed across topics]

## 9. Project structure

```
prepiq/
├── app.py                 # Streamlit entry point and page routing
├── requirements.txt
├── .streamlit/config.toml # Purple dark theme
├── data/
│   ├── questions.csv      # Interview and HR question bank
│   ├── aptitude.csv       # Aptitude questions
│   └── answers.csv        # Labeled answers for training
├── models/                # Trained model (scorer.pkl)
├── notebooks/             # EDA and modeling
└── src/
    ├── scorer.py          # Features and answer scoring
    ├── train.py           # Model comparison and training
    ├── recommender.py     # Adaptive next-question logic
    ├── report.py          # Strengths, weaknesses, missing concepts
    ├── voice.py           # Speech to text, text to speech, delivery stats
    ├── hr.py              # STAR structure check
    ├── aptitude.py        # Aptitude loader
    ├── coding.py          # Test runner
    ├── coding_bank.py     # Coding problems
    ├── rooms.py           # Practice rooms (SQLite)
    ├── auth.py            # Sign up and login
    ├── profile.py         # Per-user progress
    ├── extras.py          # Dashboard, roles, roadmap, resume analyzer, badges
    ├── landing.py         # Landing page
    └── theme.py           # Styling
```

## 10. Run locally

```bash
git clone https://github.com/asthajadhao2004-blip/prepiq.git
cd prepiq
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python -m streamlit run app.py
```

To train the scoring model on your own labeled answers:

```bash
python -m src.train
```
This compares the models, prints MAE, RMSE and Spearman, and saves the best one to `models/scorer.pkl`.

## 11. Tech stack

Python, Streamlit, scikit-learn, sentence-transformers (PyTorch), pandas, NumPy, Plotly, SpeechRecognition, gTTS, SQLite, pypdf. Deployed on Streamlit Community Cloud.

## 12. Security and privacy

- Passwords are salted and hashed (PBKDF2-SHA256), never stored as plain text. This is a demo-level login, not production security.
- Coding Practice runs student code, so it is **disabled on the public demo** and meant for local use only.
- Each user's progress is stored in a separate file. No two users share data.
- Data files containing user accounts and progress are excluded from the repository.

## 13. Limitations

- Model quality depends on the size and variety of the labeled dataset.
- Key-point matching uses exact words, so a correct answer worded differently can be marked as missing a point. The embedding score partly covers this.
- Until the model is trained on real labels, the app uses a similarity-based fallback score.
- The Resume Analyzer uses keyword matching and TF-IDF similarity. It is not a trained model.
- Accounts and scores are stored in files, which the free hosting can reset on restart.
- The free host sleeps when unused, so the first load can take about a minute.

## 14. Next steps

- Collect a larger and more varied dataset from more colleges
- Fine-tune a transformer such as DistilBERT for scoring
- Real-time voice conversation with a follow-up question engine
- Role-specific question tracks and multilingual support
- Move accounts and progress to a database (for example Supabase)
- Evaluate the recommender with real learners over several weeks

## 15. Why this project

PrepIQ gives students instant, consistent feedback at any hour, which a mock-interview partner cannot match. The scoring model is trained and validated on human labels rather than being a wrapper around a general chatbot, so its accuracy can be measured and improved.

## 16. Acknowledgements

Imarticus Learning, classmates and trainers who contributed answers and feedback. Sentence embeddings from the `sentence-transformers` project.
