from Func import *
from openai import OpenAI
from os import environ

prompt_all = json.load(open('src/prompt.json','r',encoding='utf-8'))
prompt = prompt_all['conclusion']
# prompt = prompt_all['test']

client = OpenAI(api_key=environ['ARK_API_KEY'],
                base_url="https://ark.cn-beijing.volces.com/api/v3")

files = get_files("thesis", 0)
# print(len(files))

abstract = get_abstract('thesis/xxx.pdf')
# print(abstract)

message = get_message(client,prompt,abstract)
print(message)
