import os
import json
import subprocess
import time
import shutil


def save_jsonl(datas, out_file, mode="w"):
    """Save a list of dictionaries to a JSONL file."""
    with open(out_file, mode, encoding="utf-8") as f:
        for data in datas:
            f.write(json.dumps(data, ensure_ascii=False) + "\n")


def load_jsonl(in_file):
    datas = []
    with open(in_file, "r", encoding="utf-8") as f:
        for line in f:
            datas.append(json.loads(line.strip()))
    return datas


def run_with_retries(script_file, max_retries=3, sleep_seconds=2):
    """Run a shell script with limited retries on failure."""
    for attempt in range(1, max_retries + 1):
        try:
            print(f"Attempt {attempt}/{max_retries} running: {script_file}")
            subprocess.run(["bash", script_file], check=True)
            print(f"Script {script_file} ran successfully on attempt {attempt}.")
            return  # success, exit the function
        except subprocess.CalledProcessError as e:
            print(f"Error running {script_file} (attempt {attempt}): {e}")
            if attempt < max_retries:
                print(f"Retrying in {sleep_seconds} seconds...")
                time.sleep(sleep_seconds)
            else:
                print("Max retries reached. Failing.")
                raise


def main():
    jsonl_file = "src/test_webgen-bench/test.jsonl"
    scripts_dir = "src/test_webgen-bench/scripts"
    log_file = "src/test_webgen-bench/logs.jsonl"
    os.makedirs(scripts_dir, exist_ok=True)
    os.chdir(scripts_dir)

    # Load all records from JSONL
    records = []
    with open(jsonl_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue  # skip empty lines
            record = json.loads(line)
            records.append(record)

    logs = load_jsonl(log_file)

    # Iterate through records and create/run a script for each
    for idx, record in enumerate(records):
        if idx < len(logs):
            print(f"Skipping index {idx} as it is already logged.")
            continue
        instruction = record.get("instruction", "")

        # Build the shell script content
        script_content = f"""# docker pull docker.all-hands.dev/all-hands-ai/runtime:0.25-nikolaik 

export WORKSPACE_BASE="/mnt/cache/agent/Zimu/OpenHands/workspaces/workspace_{idx}"
export LLM_API_KEY="sk-mah6FUel7jrB3lNj8c3cnqUGeKy1ovL5DAD1GFge92C7Fe864c8646B1B9DaB6C20a10A896"
export LLM_MODEL="hosted_vllm/deepseek-chat" # append [provider]/ prefix
export LLM_BASE_URL="https://platform.llmprovider.ai/v1"
export EVAL_OUTPUT_DIR="$WORKSPACE_BASE/evaluation_output"

export DEBUG=1

docker run -it \\
    --pull=always \\
    -e SANDBOX_RUNTIME_CONTAINER_IMAGE=docker.all-hands.dev/all-hands-ai/runtime:0.25-nikolaik \\
    -e SANDBOX_USER_ID=$(id -u) \\
    -e WORKSPACE_MOUNT_PATH=$WORKSPACE_BASE \\
    -e LLM_API_KEY=$LLM_API_KEY \\
    -e LLM_MODEL="$LLM_MODEL" \\
    -e LLM_BASE_URL=$LLM_BASE_URL \\
    -e LOG_ALL_EVENTS=true \\
    -v $WORKSPACE_BASE:/opt/workspace_base \\
    -v /var/run/docker.sock:/var/run/docker.sock \\
    -v ~/.openhands-state:/.openhands-state \\
    --add-host host.docker.internal:host-gateway \\
    --name openhands-app-$(date +%Y%m%d%H%M%S) \\
    docker.all-hands.dev/all-hands-ai/openhands:0.25 \\
    python -m openhands.core.main -t "Create a website app using typescript, html, and css. Your codebase should be able to be setup using 'npm install', and the service should be able to be started using 'npm run dev'.\\n\\n{instruction}" --eval-output-dir /opt/workspace_base/trajectory_outputs --max-iterations 60
"""

        script_file = f"run_{idx}.sh"

        if os.path.exists(f"workspaces/workspace_{idx}"):
            shutil.rmtree(f"workspaces/workspace_{idx}")

        # Write the script to a file
        with open(script_file, "w", encoding="utf-8") as sf:
            sf.write(script_content)

        # Make the script executable
        os.chmod(script_file, 0o755)

        run_with_retries(script_file, max_retries=5, sleep_seconds=2)

        save_jsonl([{"id": idx}], log_file, mode="a")


if __name__ == "__main__":
    main()
