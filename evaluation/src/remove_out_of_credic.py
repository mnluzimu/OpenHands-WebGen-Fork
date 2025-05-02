import os
import shutil
from tqdm import tqdm
import json


def load_jsonl(in_file):
    datas = []
    with open(in_file, "r", encoding="utf-8") as f:
        for line in f:
            datas.append(json.loads(line))
    return datas


def save_jsonl(datas, out_file):
    with open(out_file, "w", encoding="utf-8") as f:
        for data in datas:
            f.write(json.dumps(data, ensure_ascii=False) + "\n") 


def remove_out_of_credit(in_dir):
    in_dir = os.path.join(in_dir, "llm_completions")
    in_dirs = [os.path.join(in_dir, dirname) for dirname in os.listdir(in_dir)]
    for sample_dir in tqdm(in_dirs):
        json_files = [filename for filename in os.listdir(sample_dir) if filename.endswith(".json")]
        in_file = os.path.join(sample_dir, json_files[-1])
        with open(in_file, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except:
                raise ValueError(f"{in_file}")
        if "error" in data["fncall_response"].keys() and data["fncall_response"]["error"]["message"].startswith("More credits are required to run this request."):
            shutil.rmtree(sample_dir)


def remove_output_entries(in_dir):
    in_file = os.path.join(in_dir, "output.jsonl")
    datas = load_jsonl(in_file)
    new_datas = []
    instances = os.listdir(os.path.join(in_dir, "llm_completions"))
    for data in tqdm(datas):
        if data["instance"] is not None and data["instance"]["instance_id"] in instances:
            new_datas.append(data)
    shutil.move(in_file, os.path.join(in_dir, "output1.jsonl"))
    out_file = os.path.join(in_dir, "output.jsonl")
    save_jsonl(new_datas, out_file)
        

def main():
    in_dir = "/mnt/cache/agent/Zimu/OpenHands/evaluation/evaluation_outputs/outputs/__mnt__cache__agent__Zimu__datasets__SWE-bench_Verified-test/CodeActAgent/deepseek-chat_maxiter_30_N_v0.25.0-no-hint-run_1"
    remove_out_of_credit(in_dir)
    remove_output_entries(in_dir)
    


if __name__ == "__main__":
    main()