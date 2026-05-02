from abc import ABC, abstractmethod
from typing import List

class LLMInterface(ABC):

    @abstractmethod # اي حد هييجي ينفذ الانترفيس لابد انه ينفذ الابستراكت ميثود ومينساهاش ويضمن توحيد الهيكل في كل الكلاسيز اللي بتستخدم الانترفيس
    def set_generation_model(self, model_id: str):
        pass

    @abstractmethod
    def set_embedding_model(self, model_id: str, embedding_size: int):
        pass

    @abstractmethod
    def generate_text(self, prompt:str,chat_history:list = [], max_output_tokens:int = None, temperature: float = None):
        pass

    @abstractmethod
    def embed_text(self, prompt:str, max_output_tokens:int,document_type:str = None, temperature: float = None):
        pass

    @abstractmethod
    def construct_prompt(self, prompt: str, role: str):
        pass