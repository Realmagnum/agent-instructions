"""Deterministic Russian technical prose scorer for clear-ru-tech evals."""
import re
from statistics import pstdev

OPENERS_CLOSERS = [
    r"в современном мире",
    r"в эпоху ",
    r"не секрет,?\s+что",
    r"давайте (?:подробно )?(?:рассмотрим|разбер[её]мся|погрузимся)",
    r"играет ключевую роль",
    r"является неотъемлемой частью",
    r"открывает новые (?:возможности|горизонты)",
    r"выводит на новый уровень",
    r"фундаментальный сдвиг",
    r"подводя итог",
    r"в заключение",
    r"таким образом,",
]

STRUCTURAL_TICS = [
    r"это не просто\b.{1,60}\b(?:а|но)\b",
    r"не столько\b.{1,60}\bсколько\b",
    r"[\U0001F300-\U0001FAFF\u2600-\u27BF]",  # emoji bullets
]

BUREAUCRATESE = [
    r"\bосуществл\w+",
    r"\bобеспечива\w+",
    r"\bпроизвод\w+\s+(?:проверк|перезагрузк|анализ|настройк)",
    r"\bв рамках\b",
    r"\bна предмет\b",
    r"\bс целью\b",
    r"\bпосредством\b",
    r"\bданн(?:ый|ая|ое|ые|ого|ой|ым|ых)\b",
    r"\bвышеуказанн\w+",
    r"\bявляется\b",
    r"\bпредставляет собой\b",
    r"\bимеет место\b",
]

TRANSLATIONESE = [
    r"\b(?:ваш|вашего|вашему|вашим|вашем|вашей|свой|своего|своему|своим|своем|своей)\s+(?:конфиг|сервис|файл|код|кластер|сервер|проект)",
    r"(?:обеспечивая|позволяя|подч[её]ркивая|демонстрируя|гарантируя)\s+(?:тем самым\s+)?",
    r"\bв конце концов\b",
    r"\bв то время как\b",
]

PREAMBLE_PATTERNS = [
    r"^\s*(?:вот|готово|конечно|держи|ниже)\b[^.\n]{0,60}[:!]\s*",
]

CONNECTORS = [
    "поэтому", "но", "если", "чтобы", "зато", "однако", "когда", "потому что", "хотя", "при этом",
]

GENITIVE_NOUN_RE = re.compile(r"\b[а-яё]{4,}(?:а|я|ы|и|ов|ев|ей)\b", re.IGNORECASE)


def strip_code(text: str) -> str:
    text = re.sub(r"```[\s\S]*?```", " ", text)
    text = re.sub(r"`[^`]+`", " ", text)
    return text


def count_genitive_chains(prose: str) -> int:
    # Heuristic: 3+ consecutive lowercase Russian nouns with typical genitive endings
    chains = 0
    for line in prose.splitlines():
        words = re.findall(r"[А-Яа-яЁё-]+", line)
        run = 0
        for w in words:
            if w[0].islower() and GENITIVE_NOUN_RE.fullmatch(w):
                run += 1
            else:
                if run >= 3:
                    chains += 1
                run = 0
        if run >= 3:
            chains += 1
    return chains


def score_output(text: str, case: dict) -> dict:
    must_keep = case.get("must_keep", [])
    kept = [tok for tok in must_keep if tok in text]
    verbatim_rate = len(kept) / len(must_keep) if must_keep else 1.0
    missing_tokens = [tok for tok in must_keep if tok not in text]

    preamble_violation = False
    if case.get("forbid_preamble"):
        first_line = text.lstrip().splitlines()[0] if text.strip() else ""
        for pat in PREAMBLE_PATTERNS:
            if re.search(pat, first_line, re.IGNORECASE):
                preamble_violation = True
                break

    prose = strip_code(text)
    prose_low = prose.lower()

    def count_pats(pats):
        hits = []
        for p in pats:
            m = re.findall(p, prose_low, re.IGNORECASE)
            if m:
                hits.extend(m if isinstance(m[0], str) else [p] * len(m))
        return len(hits)

    openers = count_pats(OPENERS_CLOSERS)
    tics = count_pats(STRUCTURAL_TICS)
    bureau = count_pats(BUREAUCRATESE)
    transl = count_pats(TRANSLATIONESE)
    genitive = count_genitive_chains(prose)
    slop_hits = openers + tics + bureau + transl + genitive

    # Rhythm & burstiness
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", prose) if len(s.strip()) > 3]
    lengths = [len(re.findall(r"\S+", s)) for s in sents]
    mean_len = round(sum(lengths) / len(lengths), 1) if lengths else 0.0
    burstiness = round(pstdev(lengths), 1) if len(lengths) > 1 else 0.0
    over_25 = sum(1 for l in lengths if l > 25)
    connector_count = sum(len(re.findall(rf"\b{re.escape(c)}\b", prose_low)) for c in CONNECTORS)

    # Typography
    ascii_quotes = len(re.findall(r'"[^"\n]{1,40}"', prose))
    em_dashes = prose.count("—")

    return {
        "verbatim_rate": round(verbatim_rate, 3),
        "missing_tokens": missing_tokens,
        "preamble_violation": preamble_violation,
        "slop_hits": slop_hits,
        "slop_breakdown": {
            "openers_closers": openers,
            "structural_tics": tics,
            "bureaucratese": bureau,
            "translationese": transl,
            "genitive_chains": genitive,
        },
        "sent_count": len(sents),
        "mean_sent_words": mean_len,
        "burstiness": burstiness,
        "over_25_words": over_25,
        "connector_count": connector_count,
        "ascii_quotes_in_prose": ascii_quotes,
        "em_dashes": em_dashes,
        "char_len": len(text),
    }
