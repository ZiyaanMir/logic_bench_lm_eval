import json
import glob
import os
import tqdm

# Get all tasks in LogicBench dataset
tasks_list = []
paths = []
for path in tqdm.tqdm(glob.glob("data/LogicBench(Eval)/**/*.json", recursive=True), desc="Loading LogicBench files"):
    with open(path) as f:
        data = json.load(f)
    # get third directory name from the path
    # normalize path and split by OS separator
    parts = os.path.normpath(path).split(os.sep)
    third_dir = parts[2] if len(parts) > 2 else ""
    third_dir = third_dir.lower()
    logic_type = data["type"]
    axiom = data["axiom"]
    tasks_list += [f"{third_dir}_{logic_type}_{axiom}"]
    paths += [f"logicbench_{third_dir}_{logic_type}/{axiom}.jsonl"]
print(f"Found {len(tasks_list)}")

metrics_template = r"""
aggregate_metric_list:
  - metric: acc
    aggregation: mean
    weight_by_size: false
  - metric: acc_norm
    aggregation: mean
    weight_by_size: false
metadata:
  version: 1.0
"""

# generate yaml file for logicbench group
output_path = "config_files/logicbench.yaml"
os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, "w", encoding="utf-8") as f:
    f.write("group: logicbench\n")
    f.write("task:\n")
    for task in tasks_list:
        f.write(f"  - {task}\n")
    f.write(metrics_template)

print(f"Wrote {output_path}")

# generate yaml file for each task
template_bqa = r"""
output_type: multiple_choice
test_split: train
num_fewshot: 0
doc_to_text: "Context: {{context}}\nQuestion: {{question}}\nOptions:\n{% for c in choices %}- {{c}}\n{% endfor %}Please select the correct option.\nAnswer:"
doc_to_choice: "{{choices}}"
doc_to_target: "{{answer}}"

metric_list:
  - metric: acc
    aggregation: mean
    higher_is_better: true
  - metric: acc_norm
    aggregation: mean
    higher_is_better: true
metadata:
  version: 1.0
"""
template_mcqa = r"""
output_type: multiple_choice
test_split: train
num_fewshot: 0
doc_to_text: "Context: {{context}}\nQuestion: {{question}}\nOptions:\n{% for c in choices %}- {{c}}\n{% endfor %}Please select the correct option.\nAnswer:"
doc_to_choice: "{{choices}}"
doc_to_target: answer

metric_list:
  - metric: acc
    aggregation: mean
    higher_is_better: true
  - metric: acc_norm
    aggregation: mean
    higher_is_better: true
metadata:
  version: 1.0
"""
for task, path in zip(tasks_list, paths):
    task_name = f"task: {task}\n"
    dataset_path = "dataset_path: json\n"
    task_type = task.split("_")[0]
    dataset_kwargs = f"dataset_kwargs:\n data_files: D:\logic_bench\{path}\n"

    template = template_bqa if task_type == "bqa" else template_mcqa
    output_path = f"config_files/{task}.yaml"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(task_name)
        f.write(dataset_path)
        f.write(dataset_kwargs)
        f.write(template)

print(f"Wrote {len(tasks_list)} task yaml files to config_files/")
