from dataclasses import dataclass
from typing import Optional
from configs.env import UcEnv

@dataclass(frozen=True)
class _L2:
    token_length: int = 128
    dev: str = ""
    bst: str = "6ced4c9600974995a71c008b10e2d27a"
    prod: str = "b857b0d416b04d2d8212777c3a28f82c"

@dataclass(frozen=True)
class _L3:
    token_length: int = 256
    dev: str = ""
    bst: str = "41837f3b9b4d4daa9c3327520517abc8"
    prod: str = "b36477ae949840999f6e106459fbc5ca"

@dataclass(frozen=True)
class Setting:
    level: Optional[int] = None
    exp_path: str = "/ml/bipt_ml/mlflow_experiment"
    model_name: str = "mi_media_model"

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

    
