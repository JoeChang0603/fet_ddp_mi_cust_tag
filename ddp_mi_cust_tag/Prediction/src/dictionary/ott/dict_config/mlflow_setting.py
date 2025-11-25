from dataclasses import dataclass
from typing import Optional
from configs.env import UcEnv

@dataclass(frozen=True)
class _L2:
    token_length: int = 128
    dev: str = ""
    bst: str = "41a7cc25b7e140a89110f97fbba64465"
    prod: str = "134e8b7bb0984c939756b427f789e0e2"

@dataclass(frozen=True)
class _L3:
    token_length: int = 256
    dev: str = ""
    bst: str = "4480564f57e84506b8509220ef0300ec"
    prod: str = "374416264cb3442689101a13bf1d0729"

@dataclass(frozen=True)
class Setting:
    level: Optional[int] = None
    exp_path: str = "/ml/bipt_ml/mlflow_experiment"
    model_name: str = "mi_ott_model"

    @property
    def cfg(self):
        if self.level not in [2,3]:
            raise ValueError(f"cfg 屬性必須先設定合法的 level（目前是：{self.level}）")
        return _L3() if self.level == 3 else _L2()

    @property
    def token_length(self) -> int:
        return self.cfg.token_length

    @property
    def run_id(self) -> str:
        env = UcEnv.env
        return getattr(self.cfg, env)

    
