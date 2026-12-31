# 🎯 PrepIQ

**Intelligent Scoring and Adaptive Practice for Data Science Mock Interviews**

PrepIQ is an AI-powered interview coach for students. It scores free-text interview answers with NLP, shows which key points were missed, finds weak topics, and recommends what to practise next.

- **Live demo:** https://prepiq-hsx6s5kpzht7ybsgaiu6ch.streamlit.app
- **Built for:** Imarticus Learning, Data Science Project Competition, Dec 2026
- **Author:** Astha Jadhao

---

## 1. Problem statement

Students preparing for data science interviews rarely get objective feedback. They cannot easily tell whether an answer is good, which concepts they missed, or which topic to study next. Mock interviews with a person do not scale, and generic chatbot feedback is not measured or validated.

## 2. Solution overview

A student answers interview questions by typing or speaking. A model scores each answer from 1 to 5, the app lists the key points that were missing, and a recommender picks the next question from the student's weakest topic at a suitable difficulty. Progress is stored per user, so every student sees only their own scores.

## 3. How to try it

1. Open the live demo link above in any browser. Nothing needs to be installed.
2. Click **Start Practicing**, then use the **Sign up** tab to create an account.
3. Answer a few questions and open **Performance Reports** to see strengths, weaknesses and what to improve.

The free host sleeps when unused, so the first load can take about a minute.

## 4. Features

| Section | What it does |
|---|---|
| AI Mock Interview | Typed or spoken answers, 1 to 5 score, missing key points, model answer |
| Voice mode | Speech to text, speaking pace in words per minute, filler-word count, question read aloud |
| HR Practice | Behavioral questions with a STAR (Situation, Task, Action, Result) structure check |
| Aptitude and Reasoning | Quantitative, logical, verbal and data interpretation MCQs with explanations and timing |
| Coding Practice | 18 Python problems with automatic test cases (local use only, see Security) |
| Resume Analyzer | Skill match against a target role, section checks, optional job description similarity |
| Job Role Preparation | Readiness per role, computed from the student's own scores |
| Learning Roadmap | 7-day plan that puts the weakest skills first |
| Performance Reports | Score by section and topic, strong and weak topics, most-missed concepts, CSV download |
| Achievements and Daily Challenge | Badges, streaks and points computed from real activity |
| Practice Together | Create a room with a code, share questions, compare answers, live leaderboard |
| Accounts | Sign up and log in, with separate progress for each user |

## 5. Data

| File | Contents |
|---|---|
| `data/questions.csv` | 59 interview and HR questions across Python, SQL, Statistics, Machine Learning and HR. Each has a topic, difficulty, reference answer and key points |
| `data/aptitude.csv` | 34 multiple-choice questions in four categories (Quantitative, Logical, Verbal, Data Interpretation) with explanations |
| `data/answers.csv` | Student answers with a human score from 1 to 5, used to train the scoring model |
| `src/coding_bank.py` | 18 coding problems with test cases |

**Labeling.** Student answers are collected with a form, anonymized (no names or personal data), and scored by human raters using the rubric below. Where two raters score the same answer, agreement is measured with quadratic weighted kappa.

| Score | Meaning |
|---|---|
| 5 | Correct, complete and clear |
| 4 | Correct with a minor gap |
| 3 | Partly correct or missing important points |
| 2 | Mostly incorrect or very vague |
| 1 | Wrong, irrelevant or blank |

## 6. Methodology

1. **Collect and label** answers, then compute rater agreement.
2. **Explore** the data: score distribution, answer length against score, average score by topic.
3. **Split** into train and test sets (80/20, `random_state=42`).
4. **Engineer features** for each answer:
   - Semantic similarity to the reference answer (cosine similarity of `all-MiniLM-L6-v2` sentence embeddings)
   - Answer length in words
   - Key-point coverage, the share of expected key points found in the answer
5. **Compare models:** a baseline that predicts the mean score, Ridge regression, and Gradient Boosting.
6. **Evaluate** on the held-out test set with MAE, RMSE and Spearman correlation, and keep the best model.
7. **Analyse errors:** short answers, paraphrased correct answers, and fluent but wrong answers.
8. **Recommend** the next question: pick the topic with the lowest average score, then match difficulty to the current level (below 2.5 gives Easy, below 3.5 gives Medium, otherwise Hard).

## 7. Reproduce the results

```bash
python -m src.train
```

This script compares the three models on the test split, prints MAE, RMSE and Spearman for each, and saves the best one to `models/scorer.pkl`. The app loads that file automatically.

Until `models/scorer.pkl` exists, the app uses a simple similarity-based fallback score so the demo still works. The measured results and findings are reported in the project presentation.

## 8. Project structure

```
prepiq/
├── app.py                  # Streamlit entry point and page routing
├── requirements.txt
├── .streamlit/config.toml  # Dark purple theme
├── data/
│   ├── questions.csv
│   ├── aptitude.csv
│   └── answers.csv
├── models/                 # Trained model (scorer.pkl) is saved here
├── notebooks/
└── src/
    ├── scorer.py           # Features and answer scoring
    ├── train.py            # Model comparison and training
    ├── recommender.py      # Adaptive next-question logic
    ├── report.py           # Strengths, weaknesses, missing concepts
    ├── voice.py            # Speech to text, text to speech, delivery stats
    ├── hr.py               # STAR structure check
    ├── aptitude.py         # Aptitude loader
    ├── coding.py           # Test runner
    ├── coding_bank.py      # Coding problems
    ├── rooms.py            # Practice rooms (SQLite)
    ├── auth.py             # Sign up and login
    ├── profile.py          # Per-user progress
    ├── extras.py           # Dashboard, roles, roadmap, resume analyzer, badges
    ├── landing.py          # Landing page
    └── theme.py            # Styling
```

## 9. Run locally

```bash
git clone https://github.com/asthajadhao2004-blip/prepiq.git
cd prepiq
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run app.py
```

On macOS or Linux, activate with `source venv/bin/activate`.

## 10. Tech stack

Python, Streamlit, scikit-learn, sentence-transformers (PyTorch), pandas, NumPy, Plotly, SpeechRecognition, gTTS, SQLite and pypdf. Deployed on Streamlit Community Cloud.

## 11. Security and privacy

- Passwords are salted and hashed with PBKDF2-SHA256 and never stored as plain text. This is a demo-level login, not production security.
- Coding Practice runs student code, so it is **disabled on the public demo** and meant for local use only.
- Each user's progress is stored in a separate file, so users never see each other's data.
- Account and progress files are excluded from the repository.

## 12. Limitations

- Model quality depends on the size and variety of the labeled dataset.
- Key-point matching uses exact words, so a correct answer worded differently can be marked as missing a point. The embedding score partly covers this.
- The Resume Analyzer uses keyword matching and TF-IDF similarity. It is not a trained model.
- Accounts and scores are stored in files, which the free host can reset when the app restarts.
- Free hosting sleeps when unused, so the first load can be slow.

## 13. Next steps

- Collect a larger and more varied dataset from more colleges
- Fine-tune a transformer such as DistilBERT for scoring
- Real-time voice conversation with follow-up questions
- Role-specific question tracks and multilingual support
- Move accounts and progress to a database such as Supabase
- Evaluate the recommender with real learners over several weeks

## 14. Why this project

PrepIQ gives students instant, consistent feedback at any hour, which a practice partner cannot match. The scoring model is trained and validated on human labels rather than being a wrapper around a general chatbot, so its accuracy can be measured and improved.

## 15. Acknowledgements

Imarticus Learning, and the classmates and trainers who contributed answers and feedback. Sentence embeddings come from the `sentence-transformers` project.
