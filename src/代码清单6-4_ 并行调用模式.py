"""
并行调用示例
演示无依赖步骤的并行执行
"""

import concurrent.futures
import time


def parallel_tool_chaining():
    """并行调用示例：获取多个信息源"""
    print("=== 并行调用示例：多信息源查询 ===")

    info_sources = [
        {"name": "GitHub", "type": "repo_stats"},
        {"name": "npm", "type": "package_version"},
        {"name": "天气API", "type": "weather"},
        {"name": "新闻API", "type": "news"}
    ]

    def fetch_source(source: dict) -> dict:
        """模拟单个信息源查询"""
        source_name = source["name"]
        if source_name == "GitHub":
            time.sleep(0.5)
            return {"source": "GitHub", "data": {"stars": 1234, "forks": 567}}
        elif source_name == "npm":
            time.sleep(0.3)
            return {"source": "npm", "data": {"version": "2.1.0", "downloads": 9876}}
        elif source_name == "天气API":
            time.sleep(0.4)
            return {"source": "天气API", "data": {"temp": 22, "condition": "晴"}}
        elif source_name == "新闻API":
            time.sleep(0.6)
            return {"source": "新闻API", "data": {"headlines": ["新闻1", "新闻2"]}}

    print("\n--- 串行执行 ---")
    start_serial = time.time()
    serial_results = []
    for source in info_sources:
        result = fetch_source(source)
        serial_results.append(result)
        print(f"  {result['source']}: OK")
    serial_time = time.time() - start_serial
    print(f"  总耗时: {serial_time:.2f}秒")

    print("\n--- 并行执行 ---")
    start_parallel = time.time()
    with concurrent.futures.ThreadPoolExecutor() as executor:
        future_to_source = {executor.submit(fetch_source, s): s for s in info_sources}
        parallel_results = []
        for future in concurrent.futures.as_completed(future_to_source):
            result = future.result()
            parallel_results.append(result)
            print(f"  {result['source']}: OK")
    parallel_time = time.time() - start_parallel
    print(f"  总耗时: {parallel_time:.2f}秒")

    print(f"\n=== 性能对比 ===")
    print(f"串行耗时: {serial_time:.2f}秒")
    print(f"并行耗时: {parallel_time:.2f}秒")
    print(f"加速比: {serial_time/parallel_time:.2f}x")

    return {
        "serial_time": serial_time,
        "parallel_time": parallel_time,
        "speedup": serial_time / parallel_time
    }


result = parallel_tool_chaining()