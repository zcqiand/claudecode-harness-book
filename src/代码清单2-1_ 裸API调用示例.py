"""
裸API调用：不经过任何Harness处理的直接调用
这是一个真实可运行的脚本
"""
from anthropic import Anthropic

client = Anthropic()

def modify_port_bare(prompt: str) -> dict:
    """
    裸API调用：直接给Prompt，让模型自己理解任务
    
    问题：模型不知道项目结构，不知道文件在哪，
    不知道config.json和package.json的关系
    """
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        temperature=0.7,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    return {
        "text": response.content[0].text,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens
    }

# 执行任务
result = modify_port_bare(
    "请将项目中 config.json 文件里的服务器端口从 3000 改为 8080"
)

print(f"消耗Token: {result['input_tokens'] + result['output_tokens']}")
print(f"模型回复:\n{result['text']}")