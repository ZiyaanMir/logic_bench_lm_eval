import json
import glob
import os
import tqdm

print("Processing LogicBench BQA dataset...")
total_rows = 0
for path in tqdm.tqdm(glob.glob("data/LogicBench(Eval)/BQA/**/*.json", recursive=True), desc="Loading BQA files"):
    with open(path) as f:
        data = json.load(f)
    axiom = data.get("axiom", "")
    logic_type = data.get("type", "")
    rows = []
    id = 1
    for sample in data["samples"]:
        context = sample["context"]
        for qa in sample["qa_pairs"]:
            rows.append({
                "id": id,
                "context": context,
                "question": qa["question"],
                "choices": ["yes", "no"],
                "answer": qa["answer"].strip().lower(),  # "yes"/"no"
                "axiom": axiom,
                "logic_type": logic_type,
            })
            id += 1

    os.makedirs(f"logicbench_bqa_{logic_type}", exist_ok=True)
    with open(f"logicbench_bqa_{logic_type}/{axiom}.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    total_rows += len(rows)

print(f"Wrote {total_rows} examples")
print("Processing LogicBench BQA dataset... Done!")

print("Processing LogicBench MCQA dataset...")

total_rows = 0
for path in tqdm.tqdm(glob.glob("data/LogicBench(Eval)/MCQA/**/*.json", recursive=True), desc="Loading MCQA files"):
    with open(path) as f:
        data = json.load(f)
    axiom = data.get("axiom", "")
    logic_type = data.get("type", "")
    rows = []
    id = 1
    for sample in data["samples"]:
        context = sample["context"]
        question = sample["question"]
        choices = list(sample["choices"].values())
        answer = int(sample["answer"][-1]) - 1
        rows.append({
            "id": id,
            "context": context,
            "question": question,
            "choices": choices,
            "answer": answer,  # "yes"/"no"
            "axiom": axiom,
            "logic_type": logic_type,
        })
        id += 1
    os.makedirs(f"logicbench_mcqa_{logic_type}", exist_ok=True)
    with open(f"logicbench_mcqa_{logic_type}/{axiom}.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    total_rows += len(rows)

print(f"Wrote {total_rows} examples")
print("Processing LogicBench MCQA dataset... Done!")
