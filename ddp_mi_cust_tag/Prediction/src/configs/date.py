# import json
# from enum import Enum
# from utilts.spark import get_dbutils


# class Dates(str, Enum):
#     """
#     封裝日期相關參數的列舉類別。

#     屬性：
#       year_month   — 'YYYYMM' 格式的年月
#       txdate       — 'YYYYMMDD' 格式的主要交易日期
#       txdate1      — 同 txdate，一般用於拼接字串
#       last02txdate — 主要交易日期往前推 2 天的日期 (YYYYMMDD)
    
#     用法：
#       >>> Dates.txdate
#       Dates.txdate
#       >>> str(Dates.txdate)
#       '20250625'
#     """
#     year_month   = dates["year_month"]
#     txdate       = dates["txdate"]
#     txdate1      = dates["txdate1"]
#     last01txdate = dates["last01txdate"]
#     last02txdate = dates["last02txdate"]
#     last03txdate = dates["last03txdate"]
#     last01txdate1 = dates["last01txdate1"]

#     def __str__(self) -> str:
#         """
#         覆寫 __str__，直接回傳對應的字串值，方便在 f-string 中使用。
#         """
#         return self.value

from dataclasses import dataclass

@dataclass(frozen=True)
class Dates:
    year_month: str
    txdate: str
    txdate1: str
    last01txdate: str
    last02txdate: str
    last03txdate: str
    last01txdate1: str