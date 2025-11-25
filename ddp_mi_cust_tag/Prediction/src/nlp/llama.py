import asyncio

from asyncio import Semaphore, gather, sleep
from langchain.chat_models import ChatOpenAI
from databricks.sdk import WorkspaceClient
from langchain.schema import HumanMessage, SystemMessage
from typing import List

class Llama3:
    def __init__(self, host: str, api_key: str, model: str, system_prompt: str):
        self.llm = ChatOpenAI(
            temperature=0,
            # 設定模型的基礎 URL
            base_url=f"{host}/serving-endpoints/",  
            # 使用 Databricks API Token 作為 API 金鑰
            api_key=api_key,
            # 指定使用的模型  
            model=model       
        )
        self.system_prompt = system_prompt
    
    async def call_model(self, prompt: str,semaphore_period: int = 10):
        semaphore = Semaphore(semaphore_period) 
        async with semaphore:
            return await self.llm.ainvoke([
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=prompt)
            ]) 
    
    async def run_in_batches(self, prompts: List[str], batch_size: int=10, delay: int=2):
        results = []
        for i in range(0, len(prompts), batch_size):
            batch = prompts[i:i + batch_size]
            tasks = [self.call_model(p) for p in batch]
            batch_results = await gather(*tasks)
            results.extend(batch_results)
            await sleep(delay)  # 每批之間停頓，避免觸發速率限制
        return results