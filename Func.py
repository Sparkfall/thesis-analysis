import pdfplumber
import json
import os

def get_files(path, depth):
    """
    读取指定目录下文件夹层数为depth的所有文件，返回相对路径数组

    参数:
        path: 根目录路径
        depth: 目标文件夹深度（从0开始计算）

    返回:
        list: 包含所有符合条件的文件相对路径的数组
    """
    path = os.path.normpath(path)
    result = []

    # 遍历目录树
    for root, dirs, files in os.walk(path):
        relative_path = os.path.relpath(root, path)
        current_depth = relative_path.count(os.sep) if relative_path != '.' else 0

        if current_depth == depth:
            for file in files:
                file_relative_path = os.path.join(relative_path, file)
                file_relative_path = file_relative_path.replace(os.sep, '/')
                result.append(file_relative_path)

    return result
# files = get_files("C:\\Users\\32851\Desktop\论文", 0)
# print(files)

def get_message(client,prompt,context):
    """
    :param
    context: 摘要内容；

    :return:
    <json> {'Work Done': ['...'], 'Scope of Application': ['...'], 'Method Advantages': ['...']}
    """
    response = client.chat.completions.create(
        model="doubao-seed-1-6-250615",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt+context},
                ],
            }
        ],
    )

    # 测试返回内容
    # print(response.choices[0].message.content)

    return json.loads(response.choices[0].message.content)

def get_abstract(pdf_path, start_page=0, end_page=5):
    """
    提取PDF论文的Abstract
    :param pdf_path: PDF文件路径（本地文件或已下载的文件）
    :param start_page: 开始搜索的页码（论文Abstract通常在首页附近，默认0=第1页）
    :param end_page: 结束搜索的页码（默认前5页，避免无效搜索）
    :return: 清理后的Abstract文本，若未找到返回空字符串
    """
    abstract_text = ""
    # 打开PDF文件
    with pdfplumber.open(pdf_path) as pdf:
        for page_num in range(start_page, min(end_page, len(pdf.pages))):
            page = pdf.pages[page_num]
            page_text = page.extract_text_simple()
            if not page_text:
                continue

            import re
            abstract_match = re.search(
                r"(?i)^Abstract[:\s]*\n",
                page_text,
                re.MULTILINE
            )
            if abstract_match:
                abstract_start = abstract_match.end()
                next_section_match = re.search(
                    r"^(1\s+Introduction|Keywords|1\.\s+[A-Za-z]+)",
                    page_text[abstract_start:],
                    re.MULTILINE | re.IGNORECASE
                )
                if next_section_match:
                    abstract_end = abstract_start + next_section_match.start()
                    abstract_text = page_text[abstract_start:abstract_end]
                else:
                    abstract_text = page_text[abstract_start:]
                break

    if abstract_text:
        abstract_text = re.sub(r"\n+", "\n", abstract_text.strip())
        abstract_text = re.sub(r"\s{2,}", " ", abstract_text)

    return abstract_text
# if __name__ == "__main__":
#     pdf_file = "2015 Tensor Neural Networks.pdf"
#     abstract = get_abstract(pdf_file)