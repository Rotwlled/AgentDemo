import os,hashlib
from utils.logger_handler import logger
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader,TextLoader

def get_file_md5_hex(filepath:str):         # 获取文件的md5的十六进制字符串
    if not os.path.exists(filepath):        # exists判断文件或文件夹路径是否存在，false不存在，true存在
        logger.error(f"[MD5计算]文件{filepath}不存在")
        return
    if not os.path.isfile(filepath):        # isfile判断是否为文件，true为文件，false为文件夹或不存在
        logger.error(f"[MD5计算]文件{filepath}不是文件")
        return
    
    md5_obj = hashlib.md5()
    chunk_size = 4096    # 4KB分片，避免文件过大爆内存
    try:
        with open(filepath, "rb") as f: # rb以二进制读取 计算md5必须以二进制读取
            while chunk:=f.read(chunk_size):
                md5_obj.update(chunk)

        md5_hex = md5_obj.hexdigest()   #转换为16进制字符串
        return md5_hex
    except Exception as e:
        logger.error(f"计算文件{filepath}md5失败，{str(e)}")
        return None
  
def listdir_with_allowed_type(path:str,allowed_types:tuple[str]):
    files = []
    if not os.path.isdir(path):       # isdir判断是不是文件夹
        logger.error(f"[文件列表]路径{path}不是文件夹")
        return allowed_types
    
    for f in os.listdir(path):        # 列出文件夹下的所有文件和子文件夹名称
        if f.endswith(allowed_types): # endswith判断字符串是否以指定后缀结尾，true为结尾，false为不结尾
            files.append(os.path.join(path,f))
    return tuple(files)

def pdf_loader(filepath:str, password=None) -> list[Document]:
    return PyPDFLoader(filepath, password).load()

def txt_loader(filepath:str) -> list[Document]:
    return TextLoader(filepath, encoding="utf-8").load()
