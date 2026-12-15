# Study 36 v1.1.0, src/wot/outbreaks.py, MIT, Siddalingaiah H S 2026
import re
STATES = ["Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana",
          "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
          "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
          "Uttar Pradesh", "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", "Chandigarh",
          "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry"]
_ALIAS = {"orissa": "Odisha", "pondicherry": "Puducherry", "dnhaveli": "Dadra and Nagar Haveli and Daman and Diu",
          "dadranagarhaveli": "Dadra and Nagar Haveli and Daman and Diu", "damandiu": "Dadra and Nagar Haveli and Daman and Diu",
          "newdelhi": "Delhi", "nctofdelhi": "Delhi", "uttaranchal": "Uttarakhand", "kerela": "Kerala", "jk": "Jammu and Kashmir", "dnhavelidamandiu": "Dadra and Nagar Haveli and Daman and Diu", "westbengalwestbengal": "West Bengal"}


def _key(x):
    x = x if isinstance(x, str) else ""
    x = re.sub(r"(?i)idsp|ncdc|\(ihip\)|\bthe\b|\band\b|&", " ", x)
    return re.sub(r"[^a-z]", "", x.lower())


_CANON = {_key(s): s for s in STATES}


def canonical_state(raw):
    import difflib
    k = _key(raw)
    if len(k) < 3:
        return None
    if k in _CANON:
        return _CANON[k]
    if k in _ALIAS:
        return _ALIAS[k]
    m = difflib.get_close_matches(k, list(_CANON) + list(_ALIAS), n=1, cutoff=0.85)
    if not m:
        return None
    return _CANON.get(m[0]) or _ALIAS[m[0]]
