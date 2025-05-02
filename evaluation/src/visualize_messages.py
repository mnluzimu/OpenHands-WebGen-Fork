from utils import load_json
from transformers import AutoTokenizer


def visualize_messages(in_file):
    out_file = in_file.replace(".json", "_visualization.md")
    data = load_json(in_file)

    # texts = []
    # for message in data["messages"]:
    #     if message["role"] == "user":
    #         texts.append(f"User: {message["content"]}")
    #     elif message["role"] == "system":
    #         texts.append(f"System: {message["content"]}")
    #     else:
    #         texts.append(f"Agent: {message["content"]}")

    # with open(out_file, "w", encoding="utf-8") as f:
    #     f.write("\n\n".join(texts))
    model_path = "/mnt/cache/agent/Zimu/models/Qwen2.5-Coder-32B-Instruct"
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    text = tokenizer.apply_chat_template(data["messages"], tokenize=False)

    with open(out_file, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument("in_file", type=str)

    args = parser.parse_args()
    visualize_messages(args.in_file)


if __name__ == "__main__":
    main()