#!/usr/bin/env python3
"""Question-bank checker and appender for NZ learning packs.

Commands:
  init   Create the working bank from the skill's seed bank if it does not exist.
  check  Compare candidate prompts with every recorded prompt (normalised).
  add    Append approved candidates with new IDs (refuses duplicates).
  stats  Print counts per pack and subject.
"""
import argparse
import json
import re
import shutil
import sys
import unicodedata
from datetime import date
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SEED_BANK = SKILL_DIR / "assets" / "question-bank.json"
CODES = {
    "english": "EN",
    "mathematics": "MA",
    "maths": "MA",
    "science": "SC",
    "social studies": "SS",
    "te reo maori": "TR",
    "te reo māori": "TR",
}
CANON = {
    "english": "English",
    "mathematics": "Mathematics",
    "maths": "Mathematics",
    "science": "Science",
    "social studies": "Social Studies",
    "te reo maori": "Te Reo Māori",
    "te reo māori": "Te Reo Māori",
}


def normalize(text):
    s = unicodedata.normalize("NFKD", text)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def code_for(subject):
    code = CODES.get(subject.lower().strip())
    if not code:
        sys.exit(f"Unknown subject: {subject!r}. Use English, Mathematics, Science, Social Studies or Te Reo Māori.")
    return code


def canonical(subject):
    name = CANON.get(subject.lower().strip())
    if not name:
        sys.exit(f"Unknown subject: {subject!r}. Use English, Mathematics, Science, Social Studies or Te Reo Māori.")
    return name


def load_bank(path):
    path = Path(path)
    if not path.exists():
        if not SEED_BANK.exists():
            sys.exit(f"Bank not found and seed missing: {path}")
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SEED_BANK, path)
        print(f"Initialised {path} from seed bank.")
    return json.loads(path.read_text(encoding="utf-8"))


def save_bank(path, bank):
    bank["lastUpdated"] = date.today().isoformat()
    Path(path).write_text(json.dumps(bank, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def iter_items(bank):
    for pack in bank.get("packs", []):
        for item in pack.get("questions", []):
            yield pack, item


def load_candidates(args):
    if args.candidates:
        data = json.loads(Path(args.candidates).read_text(encoding="utf-8"))
        if not isinstance(data, list):
            sys.exit("Candidates file must contain a JSON array.")
        out = []
        for entry in data:
            if isinstance(entry, str):
                out.append({"prompt": entry})
            elif isinstance(entry, dict) and entry.get("prompt"):
                out.append(entry)
            else:
                sys.exit("Each candidate must be a prompt string or an object with a prompt field.")
        return out
    if args.text:
        return [{"prompt": args.text}]
    sys.exit("Provide --candidates FILE or --text PROMPT.")


def cmd_init(args):
    bank = load_bank(args.bank)
    print(f"Bank ready: {args.bank} ({sum(len(p['questions']) for p in bank['packs'])} items)")


def cmd_check(args):
    bank = load_bank(args.bank)
    existing = {(item["subject"], item["normalized"]): item for _, item in iter_items(bank)}
    candidates = load_candidates(args)
    duplicates = 0
    for cand in candidates:
        subject = canonical(cand.get("subject") or args.subject)
        if not subject:
            sys.exit("Provide --subject or a subject field on every candidate.")
        prompt = cand["prompt"]
        key = (subject, normalize(prompt))
        if key in existing:
            item = existing[key]
            duplicates += 1
            print(f"DUPLICATE [{item['id']}] {prompt[:100]}")
        else:
            print(f"OK: {prompt[:100]}")
    print(f"\n{len(candidates)} checked, {duplicates} duplicate(s).")
    return 1 if duplicates else 0


def cmd_add(args):
    bank = load_bank(args.bank)
    subject = canonical(args.subject)
    code = code_for(subject)
    existing = {(item["subject"], item["normalized"]): item for _, item in iter_items(bank)}
    candidates = load_candidates(args)
    dupes = []
    for cand in candidates:
        if (subject, normalize(cand["prompt"])) in existing:
            dupes.append(cand["prompt"])
    if dupes:
        for prompt in dupes:
            print(f"REFUSED duplicate: {prompt[:100]}")
        sys.exit("Nothing added. Rewrite the duplicate prompts first.")

    prefix = f"{code}{args.edition}-"
    numbers = []
    for _, item in iter_items(bank):
        match = re.fullmatch(re.escape(prefix) + r"(\d{2,})", item["id"])
        if match:
            numbers.append(int(match.group(1)))
    start = max(numbers, default=0) + 1

    pack = next((p for p in bank["packs"] if p["id"] == args.pack_id), None)
    if pack is None:
        pack = {
            "id": args.pack_id,
            "date": date.today().isoformat(),
            "file": args.pack_file or "",
            "pdf": args.pdf or "",
            "note": args.note or "",
            "questions": [],
        }
        bank["packs"].append(pack)

    appended = []
    for offset, cand in enumerate(candidates):
        qid = f"{prefix}{start + offset:02d}"
        prompt = cand["prompt"].strip()
        item = {
            "id": qid,
            "subject": subject,
            "level": cand.get("level", args.level),
            "skill": cand.get("skill", "mixed"),
            "prompt": prompt,
            "normalized": normalize(prompt),
            "answerRef": cand.get("answerRef", args.answer_ref),
            "pack": args.pack_id,
        }
        pack["questions"].append(item)
        appended.append(qid)
        print(f"ADDED {qid}: {prompt[:90]}")

    save_bank(args.bank, bank)
    print(f"\n{len(appended)} item(s) added to {args.pack_id} in {args.bank}.")


def cmd_stats(args):
    bank = load_bank(args.bank)
    for pack in bank["packs"]:
        counts = {}
        for item in pack["questions"]:
            counts[item["subject"]] = counts.get(item["subject"], 0) + 1
        print(f"{pack['id']}: {len(pack['questions'])} items")
        for subject, count in sorted(counts.items()):
            print(f"  {subject}: {count}")
    all_norms = [(i['subject'], i['normalized']) for _, i in iter_items(bank)]
    print(f"Total: {len(all_norms)} items, {len(all_norms) - len(set(all_norms))} duplicate(s) inside the bank.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("--bank", required=True)
    p_init.set_defaults(func=cmd_init)

    p_check = sub.add_parser("check")
    p_check.add_argument("--bank", required=True)
    p_check.add_argument("--subject")
    p_check.add_argument("--candidates", help="JSON array of strings or {prompt, subject?} objects")
    p_check.add_argument("--text", help="A single prompt to check")
    p_check.set_defaults(func=cmd_check)

    p_add = sub.add_parser("add")
    p_add.add_argument("--bank", required=True)
    p_add.add_argument("--subject", required=True)
    p_add.add_argument("--pack-id", required=True)
    p_add.add_argument("--edition", required=True, type=int, help="Edition number used in IDs, e.g. 3 -> EN3-01")
    p_add.add_argument("--answer-ref", default="", help="Answer-key page(s), e.g. P.27")
    p_add.add_argument("--level", default="2-3")
    p_add.add_argument("--pack-file", default="")
    p_add.add_argument("--pdf", default="")
    p_add.add_argument("--note", default="")
    p_add.add_argument("--candidates")
    p_add.add_argument("--text")
    p_add.set_defaults(func=cmd_add)

    p_stats = sub.add_parser("stats")
    p_stats.add_argument("--bank", required=True)
    p_stats.set_defaults(func=cmd_stats)

    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
