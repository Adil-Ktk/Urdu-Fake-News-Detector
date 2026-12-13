import csv
import pickle

from flask import Flask, render_template, request

from preprocess import clean

with open("outputs/model.pkl", "rb") as f:
    saved = pickle.load(f)
model = saved["model"]
VOCAB = model.named_steps["tfidf"].vocabulary_

# Model comparison from train.ipynb: whole test set (2.5) and the Bend the Truth part of it
with open("outputs/results_per_source.csv", encoding="utf-8") as f:
    HARD = {r["Model"]: float(r["Bend the Truth"]) * 100 for r in csv.DictReader(f)}
with open("outputs/results.csv", encoding="utf-8") as f:
    RESULTS = [{"name": r["Model"], "acc": float(r["Accuracy"]) * 100, "hard": HARD[r["Model"]]}
               for r in csv.DictReader(f)]

EXAMPLES = {
    "real": "لاہور: پاکستان کرکٹ ٹیم نے آج قذافی اسٹیڈیم میں کھیلے گئے دوسرے ون ڈے میچ میں نیوزی لینڈ کو پانچ وکٹوں سے شکست دے کر سیریز میں ایک صفر کی برتری حاصل کر لی۔ نیوزی لینڈ نے پہلے بیٹنگ کرتے ہوئے مقررہ پچاس اوورز میں دو سو اسی رنز بنائے۔ جواب میں پاکستان نے ہدف اڑتالیسویں اوور میں حاصل کر لیا۔ کپتان بابر اعظم نے شاندار سنچری اسکور کی اور میچ کے بہترین کھلاڑی قرار پائے۔",
    "fake": "لاہور: پاکستان کرکٹ بورڈ نے اعلان کیا ہے کہ قومی ٹیم کے تمام کھلاڑیوں کو اگلے ماہ سے ہر میچ جیتنے پر ایک کروڑ روپے انعام دیا جائے گا۔ چیئرمین پی سی بی کے مطابق یہ رقم ایک غیر ملکی کمپنی ادا کرے گی جبکہ ہارنے والے کھلاڑیوں کو فوری طور پر ٹیم سے نکال دیا جائے گا۔",
}

app = Flask(__name__)


def known(text):
    return sum(w in VOCAB for w in clean(text).split())


def unreverse(text):
    """Urdu copied from a terminal or PDF often arrives letter-reversed; flip it back if that reads better."""
    flipped = "\n".join(line.strip()[::-1] for line in text.splitlines())
    return (flipped, True) if known(flipped) > known(text) else (text, False)


@app.route("/", methods=["GET", "POST"])
def index():
    text, result, error, flipped = "", None, None, False
    if request.method == "POST":
        text = request.form.get("news", "")[:20000].strip()
        text, flipped = unreverse(text)
        cleaned = clean(text)
        if not cleaned:
            error = "The text has no Urdu letters. Paste or type the news in Urdu script."
        else:
            p_real = model.predict_proba([cleaned])[0][1]
            result = {
                "real": p_real >= 0.5,
                "confidence": round(max(p_real, 1 - p_real) * 100, 1),
                "short": len(cleaned.split()) < 20,
            }
    return render_template("index.html", text=text, result=result, error=error, flipped=flipped,
                           examples=EXAMPLES, results=RESULTS, model_name=saved["name"],
                           n_train=saved["n_train"], n_test=saved["n_test"],
                           accuracy=round(saved["accuracy"] * 100, 1))


if __name__ == "__main__":
    # Self-check: reversed input is restored
    sample = EXAMPLES["real"]
    assert unreverse(sample[::-1])[0] == sample and unreverse(sample) == (sample, False)
    app.run(debug=True)
