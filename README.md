# Sach ya Jhoot (سچ یا جھوٹ): Urdu Fake News Detection

A machine learning web app that reads an Urdu news article and predicts whether it is **real** or **fake**, with a confidence score.

Five classical models were trained and compared on Urdu news. The deployed model, Logistic Regression on TF-IDF features, reaches **81.2% accuracy** and catches **84.0% of fake articles** on 2,109 test articles.

> **The model judges how an article is written. It cannot check whether an event really happened.** Use it as a screening aid, not as a fact-checker.

![The web app showing a FAKE verdict for an Urdu article](docs/app.png)

## Contents

- [Features](#features)
- [Quick start](#quick-start)
- [How it works](#how-it-works)
- [Datasets](#datasets)
- [Results](#results)
- [Retraining the models](#retraining-the-models)
- [Project structure](#project-structure)
- [Limitations](#limitations)
- [References](#references)
- [License](#license)

## Features

- **Three verdicts:** Real, Fake, or Unsure when the confidence is below 60%.
- **Urdu-first input:** right-to-left text box, Nastaliq font and a live word counter.
- **Reversed text repair:** Urdu copied from some terminals and PDFs arrives with its letters backwards; the app detects this and restores the order.
- **Transparent results:** the page shows how all five models scored and why one was chosen.
- **Works offline:** the trained model and fonts are included. The layout also adapts to phones.

## Quick start

The trained model is included, so you can run the app without downloading any dataset. Developed and tested with Python 3.14 on Windows.

```bash
git clone https://github.com/Adil-Ktk/Urdu-Fake-News-Detector.git
cd Urdu-Fake-News-Detector

python -m venv .venv
.venv\Scripts\activate          # macOS / Linux: source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000> and paste an article, or select **Real example** or **Fake example**. More articles to try are in [`test_examples.txt`](test_examples.txt).

The model file was saved with scikit-learn 1.9.1. If another version gives a warning or error when loading it, run `pip install scikit-learn==1.9.1`.

`python app.py` starts Flask's development server in debug mode. It is meant for local use, not for public hosting.

## How it works

```mermaid
flowchart LR
    A[Urdu article] --> B[Clean text<br/>preprocess.py]
    B --> C[TF-IDF<br/>20,000 words]
    C --> D[Logistic Regression]
    D --> E{Confidence<br/>60% or more?}
    E -->|Yes| F[Real or Fake]
    E -->|No| G[Unsure]
```

1. **Clean.** Remove source tags, diacritics, digits, punctuation, non-Urdu characters and stopwords, and unify letter forms. Training and the web app share the same `clean()` function.
2. **Vectorize.** TF-IDF turns the remaining words into numbers. It is fitted inside a scikit-learn pipeline, so validation folds never influence it.
3. **Predict.** The model returns the probability that the article is real. The confidence shown is the probability of the predicted class.

**Built with:** Python, scikit-learn, pandas, Flask, HTML, CSS and JavaScript.

## Datasets

| Dataset | Size | How fakes were made | Used for |

|---|---|---|---|

| [Ax-to-Grind Urdu](https://github.com/Sheetal83/Ax-to-Grind-Urdu-Dataset) | 10,083 items (9,235 after cleaning), 15 topics | False claims labelled by journalists | Deployed model |
| [Bend the Truth](https://github.com/MaazAmjad/Datasets-for-Urdu-news) | 900 articles, 5 topics | Real articles rewritten with false facts by journalists | Deployed model |
| [Notri-Fact](https://www.kaggle.com/datasets/tridata/notri-fact-real-and-unreal-urdu-news) | 13,388 articles | Labels follow the news outlet | Experiment 1 only |
| [`my_test_samples.csv`](data/my_test_samples.csv) | 20 articles, 10 topics | Hand-written for this project | Independent check |

The three public datasets are not included in this repository. Download them from their authors and follow their terms of use.

## Results

Precision, recall and F1 are for the **Fake** class.

### Deployed experiment: Ax-to-Grind Urdu + Bend the Truth

8,026 training articles and 2,109 test articles.

| Model | Accuracy | Precision | Recall | F1 | Accuracy on Bend the Truth only |

|---|---|---|---|---|---|
| Random Forest | 81.3% | 77.7% | 86.9% | 82.1% | 46.9% |
| **Logistic Regression (deployed)** | **81.2%** | **79.1%** | **84.0%** | **81.5%** | **60.7%** |
| Linear SVM | 80.8% | 78.7% | 83.5% | 81.1% | 59.5% |
| Naive Bayes | 78.9% | 75.5% | 84.6% | 79.8% | 53.4% |
| Decision Tree | 74.9% | 71.9% | 80.5% | 76.0% | 59.5% |

**Why Logistic Regression and not Random Forest?** Random Forest scores slightly higher overall, but falls below 50% on Bend the Truth, where a fake differs from the real article in only a few facts. Logistic Regression has the best worst-case accuracy across the two datasets.

![Bar chart comparing the five models](outputs/model_comparison.png)

### Why the first dataset was replaced

The project began with Notri-Fact, where the best model reached **88.7%** accuracy. That score was misleading:

- The phrase "92 نیوز" (92 News) appears in 89.7% of its real articles but only 3.4% of its fake ones, so the labels largely reveal the news outlet.
- Adding the neutral phrase "تفصیلات کے مطابق" ("according to details") to a true story dropped its probability of being real from 0.82 to 0.04.
- On the 20 hand-written articles, its Logistic Regression model caught only 1 of 10 fakes.

| Logistic Regression trained on | Hand-written articles correct | Fakes caught |

|---|---|---|
| Notri-Fact | 10 / 20 | 1 / 10 |
| Ax-to-Grind Urdu + Bend the Truth | **16 / 20** | **8 / 10** |

The lower test score belongs to the more useful model.

## Retraining the models

1. Download the datasets linked above and place them like this:

   ```text
   data/
   ├── ax_to_grind.csv                          "Combined .csv" from the repository, renamed
   ├── bend_the_truth/                          from "Urdu Fake News Dataset.zip", folder 1.Corpus
   │   ├── Train/  (Real/ and Fake/)
   │   └── Test/   (Real/ and Fake/)
   ├── Notri-Fact_Real_Unreal_Urdu_NEWS.xlsx
   └── my_test_samples.csv                      already included
   ```

2. Run every cell of [`train.ipynb`](train.ipynb), for example with `jupyter notebook train.ipynb`. A full run takes roughly 10 to 20 minutes.
3. Restart the app to load the new model.

The notebook saves the model, the results tables and the charts to `outputs/`. Two things to know:

- `outputs/results_per_source.csv`, which feeds the Bend the Truth column in the app, is not written by the notebook. Update it from the "Accuracy per source dataset" table after retraining.
- The word clouds use the Windows font Tahoma. On another system, change `FONT` in the notebook to any font with Urdu letters.

## Project structure

```text
├── app.py                  Flask app: loads the model and serves the page
├── preprocess.py           Urdu text cleaning, shared by the app and the notebook
├── train.ipynb             Data checks, training, evaluation and charts
├── requirements.txt        Python packages
├── test_examples.txt       Articles to paste into the app, with expected verdicts
├── data/                   Hand-written test set; the datasets go here
├── docs/                   README screenshots
├── outputs/                Trained model, results tables and charts
├── static/                 CSS, JavaScript and fonts
└── templates/index.html    Web page
```

Run `python preprocess.py` to check the text cleaning rules.

## Limitations

- **It does not check facts.** A well-written false story can pass as real. The app rates an impossible story about a batter scoring 100 runs in one over as Real with about 90% confidence.
- **Subtle fakes are hard.** Accuracy on Bend the Truth is only 60.7%, because word frequencies cannot detect a changed name or number.
- **It does not transfer well to new sources.** Training on one dataset and testing on the other gives 52% to 55% accuracy, close to guessing.
- **The test scores are slightly optimistic.** The deployed model was chosen by comparing test-set accuracy per dataset. The hand-written articles were not used in that choice, but 20 articles is a small sample.
- **Short texts and new topics are less reliable.** The app works best with 50 or more words.

Possible next steps are an Urdu BERT-style language model, more varied training data, and regular retraining on recent news.

## References

1. S. Harris, J. Liu, H. J. Hadi and Y. Cao, "Ax-to-Grind Urdu: Benchmark Dataset for Urdu Fake News Detection," 2024. [arXiv:2403.14037](https://arxiv.org/abs/2403.14037)
2. M. Amjad, G. Sidorov, A. Zhila, H. Gómez-Adorno, I. Voronkov and A. Gelbukh, "'Bend the Truth': Benchmark Dataset for Fake News Detection in Urdu Language and Its Evaluation," *Journal of Intelligent & Fuzzy Systems*, vol. 39, no. 2, pp. 2457–2469, 2020. [doi:10.3233/JIFS-179905](https://doi.org/10.3233/JIFS-179905)
3. Notri-Fact Real and Unreal Urdu News, [Kaggle](https://www.kaggle.com/datasets/tridata/notri-fact-real-and-unreal-urdu-news).

## License

This project's code is not released under an open-source license. The datasets belong to their authors. The bundled IBM Plex Sans and Noto Nastaliq Urdu fonts use the SIL Open Font License; the license texts are in [`static/fonts`](static/fonts).

## Acknowledgements

Semester project for the Machine Learning Fundamentals course at COMSATS University Islamabad.
