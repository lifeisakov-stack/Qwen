"""Загрузка базы знаний из kb/*.md и поиск подходящей статьи."""
import re
from dataclasses import dataclass, field
from pathlib import Path

KB_DIR = Path(__file__).parent / "kb"

ESCALATION = "Сообщите о проблеме старшему или дежурному оператору."

STOP = {"не", "и", "в", "на", "с", "у", "меня", "мне", "я", "что", "как", "это", "а", "но",
        "по", "к", "за", "из", "то", "же", "ли", "бы", "есть", "нет", "очень", "вообще",
        "почему", "что-то", "делать", "помогите", "подскажите", "проблема", "пожалуйста"}


@dataclass
class Article:
    id: str
    title: str
    section: str
    keywords: list = field(default_factory=list)
    body: str = ""

    def text(self) -> str:
        return f"*{self.title}*\n\n" + self.body.strip().replace("**", "*")


def _stem(word: str) -> str:
    return word[:5] if len(word) > 5 else word


def _tokens(text: str) -> set:
    words = re.findall(r"[а-яёa-z0-9]+", text.lower().replace("ё", "е"))
    return {_stem(w) for w in words if w not in STOP and len(w) > 1}


def load_kb() -> list:
    articles = []
    for path in sorted(KB_DIR.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        m = re.search(r"^# (.+)$", raw, re.M)
        section = m.group(1).strip() if m else path.stem
        for block in re.split(r"^## ", raw, flags=re.M)[1:]:
            head, _, rest = block.partition("\n")
            hm = re.match(r"(KB-\d+)\.\s*(.+)", head.strip())
            if not hm:
                continue
            kw, body = [], []
            for line in rest.splitlines():
                if line.startswith("**Ключевые слова:**"):
                    kw = [k.strip() for k in line.split(":**", 1)[1].split(",") if k.strip()]
                else:
                    body.append(line)
            articles.append(Article(hm.group(1), hm.group(2).strip(), section, kw, "\n".join(body)))
    return articles


def search(question: str, articles: list, min_score: float = 1.0):
    """Возвращает (статья, score) лучшего совпадения или (None, 0)."""
    q = _tokens(question)
    if not q:
        return None, 0
    best, best_score = None, 0.0
    for a in articles:
        score = 0.0
        for phrase in a.keywords:
            p = _tokens(phrase)
            if p and p <= q:
                score += 2 + len(p)          # фраза целиком
            else:
                score += len(p & q) * 0.7    # частичное совпадение
        score += len(_tokens(a.title) & q) * 1.5
        if score > best_score:
            best, best_score = a, score
    return (best, best_score) if best_score >= min_score else (None, 0)


def kb_as_text(articles: list) -> str:
    return "\n\n".join(f"[{a.id}] {a.section} / {a.title}\nКлючевые слова: {', '.join(a.keywords)}\n{a.body.strip()}"
                       for a in articles)
