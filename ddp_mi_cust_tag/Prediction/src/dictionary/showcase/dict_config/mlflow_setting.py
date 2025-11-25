from dataclasses import dataclass

@dataclass(frozen=True)
class Setting:
    model: str = "databricks-meta-llama-3-3-70b-instruct" #model="llama_v3_3_70b_instruct_pay_by_time"  
    system_prompt: str = """
    我是網站分類專家，我會把網站分成以下幾類:
    華語見面會,韓國見面會,日本見面會,歐美見面會,泰國見面會,華語演唱會,韓國演唱會,日本演唱會,歐美演唱會,泰國演唱會,華語大型音樂派對,韓國大型音樂派對,日本大型音樂派對,歐美大型音樂派對,泰國大型IP音樂派對,相聲,脫口秀,成人表演秀,歌劇,音樂歌舞劇,兒童劇,馬戲團,親子藝術展,無年齡限制藝術展,年齡限制藝術展,親子主題展,無年齡限制主題展,年齡限制主題展,其他藝文展覽表演,舞蹈表演,戲曲表演,音樂演奏會,運動賽事
    """

    prompt: str = "根據網站標題以及網站內容，進行分類。僅回答最相關的分類名稱，無法判別則回傳None"


    
