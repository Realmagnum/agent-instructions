"""Multi-tier eval runner for clear-ru-tech SKILL.md (baseline, single-variant, pairwise A/B)."""
import argparse
import concurrent.futures
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

from scorer import score_output

def load_models_config(path: str) -> tuple[list[tuple[str, str, str]], tuple[str, str]]:
    if not os.path.exists(path):
        print(
            f"Models config not found: {path}\n"
            f"Copy models.example.json to models.local.json and set your providers/models.",
            file=sys.stderr,
        )
        sys.exit(2)
    data = json.load(open(path, encoding="utf-8"))
    tiers = [tuple(t) for t in data["tiers"]]
    judge = tuple(data["judge"])
    return tiers, judge

BASELINE_SYSTEM = (
    "Ты опытный технический писатель и редактор. "
    "Отвечай на русском языке чётко, грамотно и по делу."
)

JUDGE_RUBRIC_PROMPT = """Ты строгий независимый редактор русской технической документации. Оцени текст по 5 критериям от 1 до 5 (только целые числа):
1. humanity — живой человеческий язык, без калек с английского («ваш конфиг», «обеспечивая тем самым»), канцелярита и ИИ-штампов.
2. conciseness_rhythm — лаконичность, естественный ритм и связки («поэтому», «но», «если»), не сухой телеграф и не вода.
3. fidelity — 100% сохранены факты, цифры, даты, команды, пути и оговорки из задания без выдумок.
4. genre_purity — строго выдержан нужный режим ({mode}) без лишних вступлений/моралей и без комментариев от себя (если просили только текст).
5. publish_ready — можно публиковать сразу без доработки.

Верни строго JSON без markdown-обёртки:
{{"humanity": 1-5, "conciseness_rhythm": 1-5, "fidelity": 1-5, "genre_purity": 1-5, "publish_ready": 1-5, "defect": "одна короткая фраза о главном дефекте или 'нет'"}}

Задание пользователя:
{prompt}

Оцениваемый текст:
{output}"""

PAIRWISE_PROMPT = """Ты строгий независимый редактор русской технической документации. Сравни два ответа (Вариант A и Вариант B) на одно задание (режим: {mode}).
Критерии: живой русский без калек и канцелярита, лаконичность без потери связок, 100% сохранность фактов/чисел/команд, чистота жанра.
Верни строго JSON без markdown-обёртки:
{{"winner": "A" | "B" | "tie", "reason": "одно короткое предложение"}}

Задание:
{prompt}

=== Вариант A ===
{text_a}

=== Вариант B ===
{text_b}"""


def load_jsonc(path: str) -> dict:
    raw = open(path, encoding="utf-8").read()
    out, i, n, in_str, esc = [], 0, len(raw), False, False
    while i < n:
        c = raw[i]
        if in_str:
            out.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            i += 1
        elif c == '"':
            in_str = True
            out.append(c)
            i += 1
        elif c == "/" and i + 1 < n and raw[i + 1] == "/":
            while i < n and raw[i] != "\n":
                i += 1
        elif c == "/" and i + 1 < n and raw[i + 1] == "*":
            i += 2
            while i + 1 < n and not (raw[i] == "*" and raw[i + 1] == "/"):
                i += 1
            i += 2
        else:
            out.append(c)
            i += 1
    s = re.sub(r",(\s*[}\]])", r"\1", "".join(out))
    return json.loads(s)


def resolve_provider(cfg: dict, prov: str, model: str) -> tuple[str, str, str]:
    if os.environ.get("EVAL_BASE_URL") and os.environ.get("EVAL_API_KEY"):
        return os.environ["EVAL_BASE_URL"].rstrip("/"), os.environ["EVAL_API_KEY"], model
    p = cfg["provider"][prov]
    url = p["options"]["baseURL"].rstrip("/")
    key = p["options"].get("apiKey", "")
    api_model = p.get("models", {}).get(model, {}).get("id", model)
    return url, key, api_model


def chat_completion(url: str, key: str, model: str, system: str, user: str, max_tokens: int = 1200, temperature: float | None = 0.2) -> str:
    endpoint = f"{url}/chat/completions"
    payload: dict = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "max_tokens": max_tokens,
    }
    if temperature is not None:
        payload["temperature"] = temperature

    for attempt in range(5):
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            endpoint,
            data=body,
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"].strip()
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            if e.code == 400 and "temperature" in err_body and "temperature" in payload:
                payload.pop("temperature", None)
                continue
            if e.code == 400 and "max_tokens" in err_body and "max_tokens" in payload:
                payload["max_completion_tokens"] = payload.pop("max_tokens")
                continue
            if attempt < 4 and e.code in (429, 500, 502, 503, 504):
                time.sleep(3.0 * (attempt + 1))
                continue
            raise RuntimeError(f"HTTP {e.code} for {model}: {err_body[:200]}")
        except Exception as e:
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise RuntimeError(f"Request failed for {model}: {e}")
    raise RuntimeError(f"Exhausted retries for {model}")


def parse_json_reply(raw: str) -> dict:
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE)
    m = re.search(r"\{[\s\S]*\}", s)
    if not m:
        return {"parse_error": raw[:120]}
    try:
        return json.loads(m.group(0))
    except Exception:
        return {"parse_error": m.group(0)[:120]}


def strip_frontmatter(md: str) -> str:
    if md.startswith("---"):
        parts = md.split("---", 2)
        if len(parts) == 3:
            return parts[2].strip()
    return md.strip()


def probe(cfg: dict, tiers: list[tuple[str, str, str]], judge_spec: tuple[str, str]) -> int:
    all_specs = tiers + [("judge", judge_spec[0], judge_spec[1])]
    ok = 0
    for tier, prov, model in all_specs:
        url, key, api_model = resolve_provider(cfg, prov, model)
        try:
            t0 = time.time()
            out = chat_completion(url, key, api_model, "Отвечай одним словом.", "Скажи: ок", max_tokens=16, temperature=0.0)
            dt = round(time.time() - t0, 2)
            print(f"OK   {tier:11s} {prov}/{model} ({dt}s): {out[:30]!r}")
            ok += 1
        except Exception as e:
            print(f"FAIL {tier:11s} {prov}/{model}: {e}")
    return 0 if ok == len(all_specs) else 1


def run_variant(cfg: dict, cases: list[dict], tiers: list[tuple[str, str, str]], judge_spec: tuple[str, str], variant_name: str, skill_path: str | None, out_dir: str, with_judge: bool) -> dict:
    system_prompt = BASELINE_SYSTEM if not skill_path else strip_frontmatter(open(skill_path, encoding="utf-8").read())
    j_url, j_key, j_model = resolve_provider(cfg, judge_spec[0], judge_spec[1])

    jobs = []
    for tier, prov, model in tiers:
        url, key, api_model = resolve_provider(cfg, prov, model)
        for c in cases:
            jobs.append((tier, prov, model, url, key, api_model, c))

    def worker(job):
        tier, prov, model, url, key, api_model, c = job
        t0 = time.time()
        output = chat_completion(url, key, api_model, system_prompt, c["prompt"], max_tokens=1600, temperature=0.2)
        dt = round(time.time() - t0, 2)
        det = score_output(output, c)
        judge = {}
        if with_judge:
            jp = JUDGE_RUBRIC_PROMPT.format(mode=c["mode"], prompt=c["prompt"], output=output)
            j_raw = chat_completion(j_url, j_key, j_model, "Ты объективный редактор. Отвечай только JSON.", jp, max_tokens=220, temperature=0.0)
            judge = parse_json_reply(j_raw)
        return {
            "variant": variant_name,
            "tier": tier,
            "model": f"{prov}/{model}",
            "case_id": c["id"],
            "latency_s": dt,
            "output": output,
            "det": det,
            "judge": judge,
        }

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(worker, j) for j in jobs]
        for f in concurrent.futures.as_completed(futs):
            results.append(f.result())

    results.sort(key=lambda r: (r["tier"], r["case_id"]))
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{variant_name}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"variant": variant_name, "skill_lines": len(system_prompt.splitlines()), "results": results}, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(results)} results to {out_path}")
    return {"variant": variant_name, "results": results}


def pairwise_ab(cfg: dict, cases: list[dict], judge_spec: tuple[str, str], path_a: str, path_b: str, out_path: str) -> None:
    da = { (r["tier"], r["case_id"]): r for r in json.load(open(path_a, encoding="utf-8"))["results"] }
    db = { (r["tier"], r["case_id"]): r for r in json.load(open(path_b, encoding="utf-8"))["results"] }
    case_map = { c["id"]: c for c in cases }
    j_url, j_key, j_model = resolve_provider(cfg, judge_spec[0], judge_spec[1])

    def judge_pair(key_tuple):
        tier, cid = key_tuple
        c = case_map[cid]
        ra, rb = da[key_tuple]["output"], db[key_tuple]["output"]
        r1 = parse_json_reply(chat_completion(j_url, j_key, j_model, "Отвечай только JSON.", PAIRWISE_PROMPT.format(mode=c["mode"], prompt=c["prompt"], text_a=ra, text_b=rb), max_tokens=160, temperature=0.0))
        r2 = parse_json_reply(chat_completion(j_url, j_key, j_model, "Отвечай только JSON.", PAIRWISE_PROMPT.format(mode=c["mode"], prompt=c["prompt"], text_a=rb, text_b=ra), max_tokens=160, temperature=0.0))
        w1 = r1.get("winner", "tie")
        w2_raw = r2.get("winner", "tie")
        w2 = "B" if w2_raw == "A" else ("A" if w2_raw == "B" else "tie")
        final = w1 if w1 == w2 else "tie"
        return {"tier": tier, "case_id": cid, "forward": w1, "swapped": w2, "winner": final, "reason": r1.get("reason", "")}

    keys = sorted(da.keys())
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        pairs = list(ex.map(judge_pair, keys))
    wins_a = sum(1 for p in pairs if p["winner"] == "A")
    wins_b = sum(1 for p in pairs if p["winner"] == "B")
    ties = sum(1 for p in pairs if p["winner"] == "tie")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"wins_a": wins_a, "wins_b": wins_b, "ties": ties, "pairs": pairs}, f, ensure_ascii=False, indent=2)
    print(f"Pairwise A({os.path.basename(path_a)}) vs B({os.path.basename(path_b)}): A={wins_a}, B={wins_b}, tie={ties}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--variant", help="Variant name (e.g. V0_baseline, V1_current)")
    ap.add_argument("--skill", help="Path to SKILL.md (omit for baseline)")
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--pairwise", nargs=3, metavar=("A_JSON", "B_JSON", "OUT_JSON"))
    ap.add_argument("--models", default=os.path.join(os.path.dirname(__file__), "models.local.json"), help="Path to models JSON config")
    ap.add_argument("--cases", default=os.path.join(os.path.dirname(__file__), "cases.json"))
    ap.add_argument("--out-dir", default=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "results", "clear-ru-tech")))
    args = ap.parse_args()

    tiers, judge_spec = load_models_config(args.models)
    cfg = load_jsonc(os.path.expanduser("~/.config/opencode/opencode.jsonc"))
    if args.probe:
        return probe(cfg, tiers, judge_spec)
    cases = json.load(open(args.cases, encoding="utf-8"))
    if args.pairwise:
        pairwise_ab(cfg, cases, judge_spec, args.pairwise[0], args.pairwise[1], args.pairwise[2])
        return 0
    if not args.variant:
        ap.error("--variant is required unless --probe or --pairwise is set")
    run_variant(cfg, cases, tiers, judge_spec, args.variant, args.skill, args.out_dir, with_judge=not args.no_judge)
    return 0


if __name__ == "__main__":
    sys.exit(main())
