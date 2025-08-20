# import torch
# from transformers import AutoTokenizer, AutoModelForCausalLM
# from xgrammar import JsonSchemaGrammar

# import json
# from typing import Dict, List, Optional, Union, Type, TypeVar
# from pydantic import BaseModel
# import re

# T = TypeVar('T', bound=BaseModel)

# class LLM:
#     def __init__(self, model_path: str = "Qwen/Qwen2.5-7B"):
#         """
#         Initialize the local Qwen model
        
#         Args:
#             model_path (str): Path to the Qwen model directory
#         """
#         self.model_path = model_path
#         self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
#         print(f"Loading model from {model_path}...")
#         self.tokenizer = AutoTokenizer.from_pretrained(model_path)
#         self.model = AutoModelForCausalLM.from_pretrained(
#             model_path,
#             torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
#             device_map="auto"
#         )
#         self.model.eval()
#         print("Model loaded successfully!")
    
#     def generate(self, 
#                 prompt: str, 
#                 max_tokens: int = 512,
#                 temperature: float = 0.7,
#                 top_p: float = 0.9,
#                 stop_sequences: Optional[List[str]] = None) -> str:
#         """
#         Generate text using the local model
        
#         Args:
#             prompt (str): Input prompt
#             max_tokens (int): Maximum number of tokens to generate
#             temperature (float): Sampling temperature
#             top_p (float): Top-p sampling parameter
#             stop_sequences (List[str], optional): Sequences to stop generation
            
#         Returns:
#             str: Generated text
#         """
#         # Tokenize input
#         inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        
#         # Generate
#         with torch.no_grad():
#             outputs = self.model.generate(
#                 **inputs,
#                 max_new_tokens=max_tokens,
#                 temperature=temperature,
#                 top_p=top_p,
#                 do_sample=True if temperature > 0 else False,
#                 pad_token_id=self.tokenizer.eos_token_id
#             )
        
#         # Decode output
#         generated_text = self.tokenizer.decode(
#             outputs[0][inputs.input_ids.shape[1]:], 
#             skip_special_tokens=True
#         )
        
#         # Handle stop sequences
#         # if stop_sequences:
#         #     for stop_seq in stop_sequences:
#         #         if stop_seq in generated_text:
#         #             generated_text = generated_text[:generated_text.find(stop_seq)]
        
#         return generated_text
    
#     def generate_with_schema(self,
#                            prompt: str,
#                            schema: Type[T],
#                            max_tokens: int = 512,
#                            temperature: float = 0.0,
#                            top_p: float = 0.9) -> T:
#         """
#         Generate structured output according to a Pydantic schema
        
#         Args:
#             prompt (str): Input prompt with schema description
#             schema (Type[T]): Pydantic model class to structure the output
#             max_tokens (int): Maximum number of tokens to generate
#             temperature (float): Sampling temperature (usually lower for structured output)
#             top_p (float): Top-p sampling parameter
            
#         Returns:
#             T: Pydantic model instance with the generated data
#         """
#         # Add schema instruction to the prompt
#         schema_instruction = f"\n\nPlease respond in JSON format according to the following schema:\n{schema.schema_json(indent=2)}\n\nRespond with JSON only, no other text, DON'T COPY FROM THE PROMPT."
#         full_prompt = prompt + schema_instruction
        
#         # Generate with lower temperature for more deterministic output
#         response = self.generate(
#             prompt=full_prompt,
#             max_tokens=max_tokens,
#             temperature=temperature,
#             top_p=top_p,
#         )


#         # Extract JSON from response
#         json_str = self._extract_json(response)
        
#         try:
#             # Parse and validate JSON against schema
#             parsed_data = json.loads(json_str)

#             print("============================================================")
#             print(response)
#             print("============================================================")
            

#             print("============================================================")
#             print(json_str)
#             print("============================================================")
            
#             return schema(**parsed_data)
#         except (json.JSONDecodeError, ValueError) as e:
#             # If first attempt fails, try with a more explicit format
#             explicit_prompt = f"{prompt}\n\nOutput ONLY a valid JSON object that conforms to this schema:\n{schema.schema_json()}\n\nJSON object:"
#             response = self.generate(
#                 prompt=explicit_prompt,
#                 max_tokens=max_tokens,
#                 temperature=temperature,
#                 top_p=top_p
#             )

#             json_str = self._extract_json(response)
#             print("============================================================")
#             print("response: ", response)
#             print("============================================================")
            
#             print("============================================================")
#             print("json_str: ", json_str)
#             print("============================================================")
#             parsed_data = json.loads(json_str)
#             return schema(**parsed_data)
    
#     def _extract_json(self, text: str) -> str:
#         """
#         Extract JSON string from text using regex
        
#         Args:
#             text (str): Text that may contain JSON
            
#         Returns:
#             str: Extracted JSON string
#         """
#         # Try to find JSON object in the text

#             # 消除所有换行符
#         text = text.replace('\n', '')
#         start = text.find('{')
#         if start == -1:
#             return ""
#         stack = []
#         for i in range(start, len(text)):
#             if text[i] == '{':
#                 stack.append('{')
#             elif text[i] == '}':
#                 stack.pop()
#                 if not stack:
#                     return text[start:i+1]
#         return ""
    
#     def chat(self, 
#              messages: List[Dict[str, str]], 
#              max_tokens: int = 512,
#              temperature: float = 0.7,
#              top_p: float = 0.9) -> str:
#         """
#         Chat with the model using messages format
        
#         Args:
#             messages (List[Dict[str, str]]): List of message dictionaries with 'role' and 'content'
#             max_tokens (int): Maximum number of tokens to generate
#             temperature (float): Sampling temperature
#             top_p (float): Top-p sampling parameter
            
#         Returns:
#             str: Generated response
#         """
#         # Convert messages to prompt format
#         prompt = self._format_messages(messages)
        
#         # Generate response
#         response = self.generate(
#             prompt=prompt,
#             max_tokens=max_tokens,
#             temperature=temperature,
#             top_p=top_p,
#         )
        
#         return response
    
#     def _format_messages(self, messages: List[Dict[str, str]]) -> str:
#         """
#         Format messages in Qwen chat format
        
#         Args:
#             messages (List[Dict[str, str]]): List of message dictionaries
            
#         Returns:
#             str: Formatted prompt
#         """
#         prompt = ""
#         for message in messages:
#             if message["role"] == "system":
#                 prompt += f"<|system|>\n{message['content']}<|end|>\n"
#             elif message["role"] == "user":
#                 prompt += f"<|user|>\n{message['content']}<|end|>\n"
#             elif message["role"] == "assistant":
#                 prompt += f"<|assistant|>\n{message['content']}<|end|>\n"
        
#         prompt += "<|assistant|>\n"
#         return prompt
    
#     def __call__(self, 
#                  prompt: str, 
#                  max_tokens: int = 512,
#                  temperature: float = 0.7,
#                  top_p: float = 0.9) -> str:
#         """
#         Direct call to generate method
#         """
#         return self.generate(prompt, max_tokens, temperature, top_p)

# # For backward compatibility
# def get_llm(model_path: str = "Qwen/Qwen2.5-7B") -> LLM:
#     """
#     Factory function to get LLM instance
    
#     Args:
#         model_path (str): Path to the Qwen model
        
#     Returns:
#         LLM: Initialized LLM instance
#     """
#     return LLM(model_path)
import torch
import xgrammar as xgr
from transformers import AutoTokenizer, AutoModelForCausalLM, AutoConfig

import json
from typing import Dict, List, Optional, Type, TypeVar
from pydantic import BaseModel

T = TypeVar('T', bound=BaseModel)

class LLM:
    def __init__(self, model_path: str = "Qwen/Qwen2.5-7B-Instruct"):
        self.model_path = model_path
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        print(f"Loading model from {model_path}...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.config = AutoConfig.from_pretrained(model_path)  # 用于 vocab_size
        self.model = AutoModelForCausalLM.from_pretrained(
            model_path,
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
            device_map="auto"
        )
        self.model.eval()
        print("Model loaded successfully!")

        # 初始化 XGrammar
        tokenizer_info = xgr.TokenizerInfo.from_huggingface(
            self.tokenizer, vocab_size=self.config.vocab_size
        )
        self.grammar_compiler = xgr.GrammarCompiler(tokenizer_info)
    
    def generate(self, 
                prompt: str, 
                max_tokens: int = 512,
                temperature: float = 0.7,
                top_p: float = 0.9,
                stop_sequences: Optional[List[str]] = None,
                grammar=None) -> str:
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        
        logits_processors = []
        if grammar is not None:
            from xgrammar.contrib.hf import LogitsProcessor
            logits_processors.append(LogitsProcessor(grammar))

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
                do_sample=True if temperature > 0 else False,
                pad_token_id=self.tokenizer.eos_token_id,
                logits_processor=logits_processors or None
            )

        generated = self.tokenizer.decode(
            outputs[0][inputs.input_ids.shape[1]:],
            skip_special_tokens=True
        )
        return generated

    def generate_with_schema(self,
                             prompt: str,
                             schema: Type[T],
                             max_tokens: int = 512,
                             temperature: float = 0.0,
                             top_p: float = 0.9) -> T:
        json_schema_model = schema
        compiled_grammar = self.grammar_compiler.compile_json_schema(json_schema_model)

        response = self.generate(
            prompt=prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
            grammar=compiled_grammar
        )
        print("============================================================")   
        print("response=\n", response)
        print("============================================================")

        parsed = json.loads(response)
        return schema(**parsed)

    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        prompt = self._format_messages(messages)
        return self.generate(prompt, **kwargs)

    def _format_messages(self, messages: List[Dict[str, str]]) -> str:
        prompt = ""
        for msg in messages:
            role = msg["role"]
            content = msg["content"]
            tag = "<|system|>" if role == "system" else "<|user|>" if role == "user" else "<|assistant|>"
            prompt += f"{tag}\n{content}<|end|>\n"
        prompt += "<|assistant|>\n"
        return prompt

    def __call__(self, prompt: str, **kwargs) -> str:
        return self.generate(prompt, **kwargs)

def get_llm(model_path: str = "Qwen/Qwen2.5-7B-Instruct") -> LLM:
    return LLM(model_path)
