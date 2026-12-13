"""Urdu text cleaning, shared by the training notebook and the Flask app."""
import re

# Leakage fix: articles open with a source tag ("لاہور 92 نیوز", "لاس اینجلس ویب ڈیسک", ...)
# whose spelling differs between Real and Fake. Drop everything up to the first tag
# in the opening characters so the model learns from the news content, not the tag.
DATELINE = re.compile(r"^.{0,40}?(?:نیوز|ڈیسک)")
# Same kind of leak in Bend the Truth: BBC page leftovers (photo credits, "also read" links)
# appear in real articles but were not copied into the journalist-written fakes.
BOILERPLATE = re.compile(r"تصویر کے کاپی رائٹ|(?:یہ بھی|اس بارے میں مزید) پڑھیے")

DIACRITICS = re.compile(r"[ً-ٰٟ]")          # zabar, zer, pesh, etc.
NON_URDU = re.compile(r"[^؀-ۿ]")                 # anything outside the Urdu block
URDU_PUNCT_DIGITS = re.compile(r"[؀-؏؛-؟٠-٭۔ۖ-ۭ۰-۹]")  # ، ؛ ؟ ۔ digits, marks

STOPWORDS = set("""
ہے ہیں ہو ہوں ہوا ہوئے ہوئی ہوگا ہوگی ہوں گے تھا تھی تھے تھیں
کا کی کے کو سے پر میں نے اور یہ وہ ایک اس ان جو کہ بھی تو ہی
گیا گئی گئے کر کرنے کیا کیے کی گئی رہا رہی رہے دیا دی دیے
لیے لئے ساتھ بعد پہلے تک جب اب یا لیکن مگر پھر اگر جس جن
کچھ کوئی سب نہ نہیں بہت والے والی والا اپنے اپنی اپنا ہم آپ
انہوں انہیں اسے ان کا جا جاتا جاتی جاتے سکتا سکتی سکتے چاہیے
""".split())


def clean(text: str) -> str:
    text = DATELINE.sub(" ", str(text), count=1)
    text = BOILERPLATE.sub(" ", text)
    text = text.replace("ي", "ی").replace("ك", "ک")       # Arabic -> Urdu letter forms
    # The dataset has no آ or ؤ at all (stripped by its authors: آج -> اج, آباد -> اباد),
    # so normal user-typed Urdu must be mapped the same way or its words are unknown to the model.
    text = text.replace("آ", "ا").replace("ؤ", "و")
    text = DIACRITICS.sub("", text)
    text = NON_URDU.sub(" ", text)
    text = URDU_PUNCT_DIGITS.sub(" ", text)
    return " ".join(w for w in text.split() if w not in STOPWORDS)


if __name__ == "__main__":
    assert clean("لاہور 92 نیوز پاکستان کرکٹ ٹیم جیت گئی۔") == "پاکستان کرکٹ ٹیم جیت"
    assert clean("لاس اینجلس ویب ڈیسک ہالی ووڈ") == "ہالی ووڈ"
    assert clean("کیا یہ سچ ہے؟ Hello 123") == "سچ"
    assert clean("پاکِستان") == "پاکستان"
    assert clean("English only") == ""
    assert clean("آج اسلام آباد") == "اج اسلام اباد"
    assert clean("تصویر کے کاپی رائٹ Getty Images یہ بھی پڑھیے معیشت") == "معیشت"
    print("preprocess OK")
