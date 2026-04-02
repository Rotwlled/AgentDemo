import os
# import sys

# # 把根目录加到 Python 搜索路径
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_chroma import Chroma
from langchain_core.documents import Document
from utils.config_handler import chroma_conf

from model.factory import embed_model

from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.path_tool import get_abs_path
from utils.file_handler import pdf_loader, txt_loader, listdir_with_allowed_type, get_file_md5_hex
from utils.logger_handler import logger



class VectorStoreService:
    def __init__(self):
        self.vector_store = Chroma(
            collection_name = chroma_conf["collection_name"],
            embedding_function = embed_model,
            persist_directory = get_abs_path(chroma_conf["persist_directory"])
        )

        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size = chroma_conf["chunk_size"],
            chunk_overlap = chroma_conf["chunk_overlap"],
            separators = chroma_conf["separators"],
            length_function = len
        )

    def get_retriever(self):
        return self.vector_store.as_retriever(search_kwargs = {"k": chroma_conf["k"]})

    def load_document(self):
         """
        从数据文件夹内读取数据文件，转为向量存入向量库
        要计算文件的MD5做去重
        :return: None
        """
         def check_md5_hex(md5_for_check:str):
             if not os.path.exists(get_abs_path(chroma_conf["md5_hex_store"])):
                 # 创建文件
                 with open(get_abs_path(chroma_conf["md5_hex_store"]), "w", encoding="utf-8") as f:
                     pass
                 return False            # md5 没处理过
             with open(get_abs_path(chroma_conf["md5_hex_store"]), "r", encoding="utf-8") as f:
                 for line in f.readlines():
                      line = line.strip()
                      if line == md5_for_check:
                          return True     # md5 处理过
                 return False            # md5 没处理过
         def save_md5_hex(md5_for_check:str):
              with open(get_abs_path(chroma_conf["md5_hex_store"]), "a", encoding="utf-8") as f:
                  f.write(md5_for_check + "\n")
         def get_file_documents(read_path:str):
             if read_path.endswith("txt"):
                 return txt_loader(read_path)
             elif read_path.endswith("pdf"):
                 return pdf_loader(read_path)
             return []
                
         allowed_files_path: list[str] = listdir_with_allowed_type(
             get_abs_path(chroma_conf["data_path"]),
             tuple(chroma_conf["allow_knowledge_file_type"])
         )

         for path in allowed_files_path:
             # 获取文件的md5
             md5_hex = get_file_md5_hex(path)

             if check_md5_hex(md5_hex):
                 logger.info(f"文件{path}的md5 {md5_hex} 已存在，跳过处理")
                 continue
             
             try:
                 document: list[Document] = get_file_documents(path)

                 if not document:
                      logger.warning(f"文件{path}没有加载到任何文档，跳过处理")
                      continue
                 
                 split_document: list[Document] = self.spliter.split_documents(document)

                 if not split_document:
                     logger.warning(f"文件{path}没有加载到任何文档，跳过处理")
                     continue
                 self.vector_store.add_documents(split_document)

                 save_md5_hex(md5_hex)

                 logger.info(f"文件{path}处理完毕")
             except Exception as e:
                 # exc_info为True会记录详细的报错堆栈，如果为False仅记录报错信息本身
                logger.error(f"[加载知识库]{path}加载失败：{str(e)}", exc_info=True)
                continue

