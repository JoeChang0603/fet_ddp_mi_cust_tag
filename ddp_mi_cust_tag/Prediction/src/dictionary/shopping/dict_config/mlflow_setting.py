from dataclasses import dataclass
from typing import Optional
from configs.env import UcEnv

@dataclass(frozen=True)
class _L2:
    token_length: int = 64
    dev: str = "7cadf8c7da42407fa2276e667a20c9a6"
    bst: str = "b606e6ab8ca54afdb8139e1cac18c6ac"
    prod: str = "86c8872740274a048d57a8ec95878e31"

@dataclass(frozen=True)
class _L3:
    token_length: int = 64
    dev: str = "55c56a9bd66e44ccbcbec728f9c637f0"
    bst: str = "741e2ec6060348bebb770301e93abb01"
    prod: str = "5ee46331b1be4724a1d9a64794d1f211"

@dataclass(frozen=True)
class Setting:
    level: Optional[int] = None
    exp_path: str = "/ml/bipt_ml/mlflow_experiment"
    model_name: str = "mns_ml_217991_m_mi_tag_shopping"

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

    
