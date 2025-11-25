from dataclasses import dataclass
from typing import Optional
from configs.env import UcEnv

@dataclass(frozen=True)
class _L2:
    token_length: int = 128
    dev: str = "8e61097e387c436894f7e4978da0cb99"
    bst: str = "734ce587200d4dbc9491314fb9505ae5"
    prod: str = "45bb7135db1942e789df5f0b0d716370"

@dataclass(frozen=True)
class _L3:
    token_length: int = 256
    dev: str = "ef9ab55d013b48e09431daa38b3ebc55"
    bst: str = "6157fffe84004b5d82a98f4ddad472fd"
    prod: str = "359d6f32e9024ed29f68758693677a85"

@dataclass(frozen=True)
class Setting:
    level: Optional[int] = None
    exp_path: str = "/ml/bipt_ml/mlflow_experiment"
    model_name: str = "mns_ml_217991_m_mi_tag_travel"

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

    
