# -*- coding: utf-8 -*-
"""
自定义翻译API实现
支持用户自定义的翻译端点
"""

import json
import requests
from typing import Dict, Any, Optional
from videotrans.configure import config
from videotrans.configure.config import tr, logs

class CustomTranslationAPI:
    """自定义翻译API类"""
    
    def __init__(self, endpoint_url: str, api_key: str = None, timeout: int = 30):
        """
        初始化自定义翻译API
        
        Args:
            endpoint_url: 翻译API端点URL
            api_key: API密钥（可选）
            timeout: 请求超时时间
        """
        self.endpoint_url = endpoint_url.rstrip('/')
        self.api_key = api_key
        self.timeout = timeout
        self.headers = {
            'Content-Type': 'application/json',
            'User-Agent': 'PyVideoTrans-CustomTranslator/1.0'
        }
        
        if api_key:
            # 常见的认证头格式
            auth_formats = [
                {'Authorization': f'Bearer {api_key}'},
                {'X-API-Key': api_key},
                {'api-key': api_key},
                {'token': api_key}
            ]
            
            for auth_header in auth_formats:
                self.headers.update(auth_header)
                # 测试哪种格式有效
                try:
                    test_response = requests.get(
                        endpoint_url.rstrip('/') + '/health' if endpoint_url.endswith('/') else endpoint_url + '/health',
                        headers=self.headers,
                        timeout=5
                    )
                    if test_response.status_code == 200:
                        break
                except:
                    continue
    
    def translate(self, text: str, source_lang: str, target_lang: str, **kwargs) -> Optional[Dict[str, Any]]:
        """
        执行翻译
        
        Args:
            text: 要翻译的文本
            source_lang: 源语言代码
            target_lang: 目标语言代码
            **kwargs: 其他参数
            
        Returns:
            翻译结果字典，包含translated_text字段
        """
        if not text.strip():
            return None
            
        # 构建请求数据
        request_data = {
            "text": text,
            "source": source_lang,
            "target": target_lang
        }
        
        # 添加额外的参数
        request_data.update(kwargs)
        
        try:
            # 发送翻译请求
            response = requests.post(
                self.endpoint_url,
                headers=self.headers,
                json=request_data,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            result = response.json()
            
            # 标准化响应格式
            return self._normalize_response(result, text, source_lang, target_lang)
            
        except requests.exceptions.Timeout:
            logs(f"翻译API请求超时: {self.endpoint_url}", level='error')
            return None
        except requests.exceptions.ConnectionError:
            logs(f"翻译API连接错误: {self.endpoint_url}", level='error')
            return None
        except requests.exceptions.HTTPError as e:
            logs(f"翻译API HTTP错误 {e.response.status_code}: {e.response.text}", level='error')
            return None
        except Exception as e:
            logs(f"翻译API未知错误: {str(e)}", level='error')
            return None
    
    def _normalize_response(self, raw_result: Dict[str, Any], original_text: str, source_lang: str, target_lang: str) -> Dict[str, Any]:
        """
        标准化API响应格式
        
        Args:
            raw_result: 原始API响应
            original_text: 原始文本
            source_lang: 源语言
            target_lang: 目标语言
            
        Returns:
            标准化的响应格式
        """
        # 尝试多种可能的字段名
        translated_text = None
        
        # 常见的翻译结果字段名
        possible_fields = [
            'translated_text', 'translation', 'result', 'output', 'text',
            'translatedText', 'translationResult', 'outputText'
        ]
        
        for field in possible_fields:
            if field in raw_result:
                translated_text = raw_result[field]
                break
        
        # 如果在第一层没找到，尝试在嵌套对象中查找
        if not translated_text:
            for key, value in raw_result.items():
                if isinstance(value, dict):
                    for field in possible_fields:
                        if field in value:
                            translated_text = value[field]
                            break
                    if translated_text:
                        break
                elif isinstance(value, str) and len(value.strip()) > 0:
                    # 如果值是字符串且不为空，可能这就是翻译结果
                    if key.lower() in ['translated', 'translation', 'result', 'output']:
                        translated_text = value
                        break
        
        # 如果仍然没找到，使用第一个非空的字符串字段
        if not translated_text:
            for key, value in raw_result.items():
                if isinstance(value, str) and value.strip() and value != original_text:
                    translated_text = value
                    break
        
        if not translated_text:
            logs(f"无法从API响应中提取翻译结果: {raw_result}", level='error')
            return None
        
        # 返回标准化格式
        return {
            "translated_text": translated_text,
            "original_text": original_text,
            "source_lang": source_lang,
            "target_lang": target_lang,
            "raw_result": raw_result,
            "api_endpoint": self.endpoint_url
        }
    
    def batch_translate(self, texts: list, source_lang: str, target_lang: str, **kwargs) -> list:
        """
        批量翻译
        
        Args:
            texts: 文本列表
            source_lang: 源语言代码
            target_lang: 目标语言代码
            **kwargs: 其他参数
            
        Returns:
            翻译结果列表
        """
        results = []
        
        for text in texts:
            result = self.translate(text, source_lang, target_lang, **kwargs)
            results.append(result)
            
            # 添加小延迟避免API限制
            if len(results) % 10 == 0:
                import time
                time.sleep(1)
        
        return results
    
    def test_connection(self) -> bool:
        """
        测试API连接
        
        Returns:
            连接是否成功
        """
        try:
            # 尝试发送一个简单的测试请求
            test_data = {
                "text": "Hello",
                "source": "en",
                "target": "zh-cn"
            }
            
            response = requests.post(
                self.endpoint_url,
                headers=self.headers,
                json=test_data,
                timeout=10
            )
            
            return response.status_code == 200
            
        except Exception as e:
            logs(f"自定义翻译API连接测试失败: {str(e)}", level='error')
            return False

def create_custom_translator(endpoint_url: str, api_key: str = None) -> CustomTranslationAPI:
    """
    创建自定义翻译器实例
    
    Args:
        endpoint_url: 翻译API端点URL
        api_key: API密钥（可选）
        
    Returns:
        CustomTranslationAPI实例
    """
    if not endpoint_url:
        raise ValueError("翻译端点URL不能为空")
    
    # 验证URL格式
    if not (endpoint_url.startswith('http://') or endpoint_url.startswith('https://')):
        endpoint_url = 'https://' + endpoint_url
    
    return CustomTranslationAPI(endpoint_url, api_key)

# 便捷函数
def translate_with_custom_api(text: str, source_lang: str, target_lang: str, 
                            endpoint_url: str, api_key: str = None) -> Optional[str]:
    """
    使用自定义API翻译文本的便捷函数
    
    Args:
        text: 要翻译的文本
        source_lang: 源语言代码
        target_lang: 目标语言代码
        endpoint_url: 翻译API端点URL
        api_key: API密钥（可选）
        
    Returns:
        翻译后的文本，失败返回None
    """
    try:
        translator = create_custom_translator(endpoint_url, api_key)
        result = translator.translate(text, source_lang, target_lang)
        
        if result:
            return result['translated_text']
        return None
        
    except Exception as e:
        logs(f"自定义翻译失败: {str(e)}", level='error')
        return None

# 支持的翻译API格式示例
API_FORMAT_EXAMPLES = {
    "google_translate_format": {
        "url": "https://api.translate.google.com/translate",
        "request_format": {
            "text": "Hello",
            "source": "en", 
            "target": "zh-cn"
        },
        "response_format": {
            "translated_text": "你好",
            "source_lang": "en",
            "target_lang": "zh-cn"
        }
    },
    "deepl_format": {
        "url": "https://api-free.deepl.com/v2/translate",
        "request_format": {
            "text": "Hello",
            "source_lang": "EN",
            "target_lang": "ZH"
        },
        "response_format": {
            "translations": [{"text": "你好"}]
        }
    },
    "azure_translator_format": {
        "url": "https://api.cognitive.microsofttranslator.com/translate",
        "request_format": {
            "text": "Hello",
            "from": "en",
            "to": "zh-Hans"
        },
        "response_format": {
            "translatedText": "你好"
        }
    }
}