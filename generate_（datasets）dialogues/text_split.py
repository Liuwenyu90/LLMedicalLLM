import os
import shutil
from modelscope.outputs import OutputKeys
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks
import json
import tiktoken
import argparse
from generate_dialogues  import DialogueGenerator

def delete_same_files(folder1, folder2):
    files1 = os.listdir(folder1)
    files2 = os.listdir(folder2)


    for file_ in files1:
        file_1,_ = os.path.splitext(file_)
        for file in files2:
            file_2, _ = os.path.splitext(file)
            if file_1 == file_2:
                os.remove(os.path.join(folder1, file_))
                print(f"{file} has been deleted from {folder1}")

def get_all_file_path(FILE_ROOT):
    '''
        获取所有文件路径
    '''
    file_paths = []
    save_paths =[]
    try:
        for root, dirs, files in os.walk(FILE_ROOT):
            for file in files:
                name, ext = os.path.splitext(file)
                if ext in ['.txt', '.docx']:
                    file_paths.append(os.path.join(root, file))
        return file_paths
    except UnicodeDecodeError as e:
        print(f"目录读取错误: {e}")
        return

import chardet

def split(file_paths):
    content_all = []

    # with open("position.txt", "r") as f:
    #     content = f.read().strip().split("\n")

    for file_path in file_paths[:1]:
        print(file_path)
        # if file_path in content:
        #     continue
        with open(file_path, 'rb') as f:
            result = chardet.detect(f.read())
            encoding_ = result['encoding']

        with open(file_path, "r",encoding=encoding_) as f:
            content = f.readlines()
        content_all.append(content)
    return content_all

def huafen(content):
    content_ = []
    for cc in content:
        p = pipeline(
            task=Tasks.document_segmentation,
            model='damo/nlp_bert_document-segmentation_chinese-base')
        if cc is not None:
            result = p(documents=cc)
            # print(result[OutputKeys.TEXT])
            amount = len(result[OutputKeys.TEXT].replace('\t', ' '))
            content_str = result[OutputKeys.TEXT].replace('\t', ' ').strip().split('\n')
            content__ = {
                "num":amount,
                "content":content_str
            }
            content_.append(content__)
    return content_

def couzheng(content_):
    contt = list(content_)
    if content_['num']<1100:
        return content_['num']
    content = []
    str_catch = ""
    for con in content_['content']:
        if len(con)>10:
            str_catch += con
        if len(str_catch) > 880:
            content.append(str_catch)
            str_catch = ""
            continue
        if con is content_['content'][-1]:
            content.append(str_catch)
    return content

def save_dialogues_to_json(dialogues, output_file):
    with open(output_file, "a", encoding="utf-8") as f:
        for dia in dialogues:
            json.dump(dia, f, ensure_ascii=False, )
            f.write('\n')

def convert_json_to_jsonl():
    #计算token
    # model_name = "gpt-3.5-turbo-0613"
    # encoding = tiktoken.encoding_for_model(model_name)
    entries = []
    with open('demo.json', 'r', encoding='utf-8') as f:
        content = json.load(f)
        for con in content:
            if con:
                # token_count = len(encoding.encode(con))
                entry = {"tittle": "心理", "num": len(con), "desc": con}
                entries.append(entry)

    # with open("demo.jsonl", "w",encoding='utf-8') as outfile:
    #     for entry in entries:
    #         json.dump(entry, outfile,ensure_ascii=False)
    #         outfile.write('\n')

    save_dialogues_to_json(entries, "demo.jsonl")



def create_qa():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file_path", type=str,
                        default=r"D:\LLMODEL\generate_dialogues\txt_file")
    parser.add_argument("--save_path", type=str,
                        default=r"D:\LLMODEL\generate_dialogues\txt_file\output_dialogues6.jsonl")
    parser.add_argument("--language", default="zh")
    parser.add_argument("--assistant_word_count", type=int, default=200)
    parser.add_argument("--human_word_count", type=int, default=50)
    parser.add_argument("--num_turn_ratios", nargs="+", type=float, default=[0.1, 0.3, 0.25, 0.2, 0.05])
    args = parser.parse_args()

    generator = DialogueGenerator()

    dialogues = []
    with open("demo.jsonl", "r", encoding='utf-8') as infile:
        for line in infile:
            contexts = json.loads(line)
            con = generator.generate_dialogues(contexts, args)
            print(con)
            dialogues.append(con)
        # 保存
    save_dialogues_to_json(dialogues, args.save_path)


def run(FILE_ROOT):
    # 获取所有文件路径
    file_paths = get_all_file_path(FILE_ROOT)

    # 读取
    content = split(file_paths)
    # 模型语义分割
    for cc in content:
        content_c = huafen(cc)
    #凑整
        content_data_all = []
        for content_ in content_c:
            content_data = couzheng(content_)
            content_data_all.extend(content_data)
        content_data = []
        for con in content_data_all:
            if len(con)>500:
                content_data.append(con)

        with open('demo.json','w',encoding='utf-8') as f:
            json.dump(content_data,f,ensure_ascii=False)

        #json 转 jsonl
        convert_json_to_jsonl()
        # 生成问答对并保存
        create_qa()

def aa():
    import json

    # 打开文件并逐行读取
    a = []
    with open(r'D:\桌面\git clone\MedicalLLM\generate_dialogues\data_\data_json_out\output_dialogues2.jsonl', 'r', encoding='utf-8') as file:
        con = file.read()
        data=json.loads(con)
        for c in data:
            a.append(c.get("dialogue"))
            # 处理数据
    with open("r'D:\桌面\git clone\MedicalLLM\generate_dialogues\data_\data_json_out\output_dialogues2.txt",encoding='utf-8') as file:
        file.write("\n".join(a))




def restore():
    # 示例用法
    # content = read_file_from_position("example.txt")
    # print(content)
    pass


if __name__ == '__main__':
    FILE_ROOT = r'D:\LLMODEL\generate_dialogues\txt_file;"'
    run(FILE_ROOT)

    #从新打开


    # aa()

    #文本去重 （txt和pdf同名不同文件）
    # folder1 = r"C:\Users\Administrator\Desktop\data"
    # folder2 = r"C:\Users\Administrator\Desktop\output_2\txt_file"
    # delete_same_files(folder1, folder2)







