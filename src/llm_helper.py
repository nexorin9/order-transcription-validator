"""LLM helper module for drug name alias matching."""
import os
from typing import Optional, List, Tuple


class DrugNameLLMHelper:
    """弱 LLM 辅助模块 - 药物别名匹配"""

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        """
        初始化 LLM 辅助模块

        Args:
            api_key: OpenAI API key，若不提供则从环境变量 OPENAI_API_KEY 读取
            base_url: LLM API 基础URL，支持本地 Ollama
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.enabled = bool(self.api_key or self._check_ollama())

    def _check_ollama(self) -> bool:
        """检查 Ollama 是否可用"""
        try:
            import requests
            resp = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return resp.status_code == 200
        except Exception:
            return False

    def match_alias(self, drug_name1: str, drug_name2: str) -> Tuple[bool, float]:
        """
        判断两个药物名称是否为同一药物的别名

        Args:
            drug_name1: 药物名称1
            drug_name2: 药物名称2

        Returns:
            (is_match, confidence) - 是否匹配 and 置信度
        """
        if not self.enabled:
            return self.fallback_to_rules(drug_name1, drug_name2)

        # 常见的药物别名映射（硬编码优先）
        alias_map = {
            ("头孢呋辛", "西力欣"): True,
            ("头孢曲松", "罗氏芬"): True,
            ("阿奇霉素", "希舒美"): True,
            ("奥美拉唑", "洛赛克"): True,
            ("兰索拉唑", "达克普隆"): True,
            ("泮托拉唑", "泰美尼克"): True,
            ("氨氯地平", "络活喜"): True,
            ("硝苯地平", "拜新同"): True,
            ("二甲双胍", "格华止"): True,
        }

        # 直接查表
        for (d1, d2), matched in alias_map.items():
            if (drug_name1 == d1 and drug_name2 == d2) or \
               (drug_name1 == d2 and drug_name2 == d1):
                return (matched, 0.95 if matched else 0.1)

        # 使用 LLM 判断
        return self._call_llm_match(drug_name1, drug_name2)

    def _call_llm_match(self, name1: str, name2: str) -> Tuple[bool, float]:
        """调用 LLM API 判断药物别名"""
        try:
            import requests
            import json

            prompt = f"""判断以下两个药物名称是否指代同一种药物：
药物1: {name1}
药物2: {name2}

请只回答 "是" 或 "否"，不需要其他解释。"""

            if self.api_key:
                # OpenAI API
                resp = requests.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "gpt-3.5-turbo",
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 10,
                    },
                    timeout=10,
                )
                answer = resp.json()["choices"][0]["message"]["content"].strip()
            else:
                # Ollama API
                resp = requests.post(
                    f"{self.base_url}/api/generate",
                    json={"model": "llama2", "prompt": prompt, "stream": False},
                    timeout=30,
                )
                answer = resp.json().get("response", "").strip()

            is_match = "是" in answer
            return (is_match, 0.8 if is_match else 0.6)

        except Exception:
            return self.fallback_to_rules(name1, name2)

    def batch_match(self, drug_pairs: List[Tuple[str, str]]) -> List[Tuple[bool, float]]:
        """
        批量匹配药物别名

        Args:
            drug_pairs: [(drug_name1, drug_name2), ...]

        Returns:
            [(is_match, confidence), ...]
        """
        return [self.match_alias(d1, d2) for d1, d2 in drug_pairs]

    def fallback_to_rules(self, drug_name1: str, drug_name2: str) -> Tuple[bool, float]:
        """
        当 LLM 不可用时，回退到规则引擎
        使用编辑距离和药名相似度
        """
        # 去除空格和剂量单位后比较
        n1 = self._normalize_name(drug_name1)
        n2 = self._normalize_name(drug_name2)

        if n1 == n2:
            return (True, 0.9)

        # 编辑距离
        distance = self._levenshtein_distance(n1, n2)
        max_len = max(len(n1), len(n2))
        similarity = 1 - distance / max_len if max_len > 0 else 0

        return (similarity > 0.8, similarity)

    def _normalize_name(self, name: str) -> str:
        """标准化药物名称：去空格、小写化"""
        return name.strip().replace(" ", "").lower()

    def _levenshtein_distance(self, s1: str, s2: str) -> int:
        """计算编辑距离"""
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)

        if len(s2) == 0:
            return len(s1)

        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row

        return previous_row[-1]