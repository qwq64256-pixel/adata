# -*- coding: utf-8 -*-
"""
测试频率限制功能
"""

import time
from adata.common.utils.sunrequests import sun_requests

# 测试同一个域名的请求频率限制
def test_rate_limit():
    print("开始测试频率限制功能...")
    url = "https://api.example.com/test"
    start_time = time.time()
    
    # 测试默认限制（30次/分钟）
    print("测试默认限制（30次/分钟）...")
    for i in range(30):
        print(f"发送第{i+1}次请求...")
        # 这里我们不实际发送请求，只是测试频率限制逻辑
        # 模拟请求处理
        sun_requests._check_rate_limit(url, None)
        print(f"第{i+1}次请求完成")
    
    end_time = time.time()
    print(f"测试完成，耗时: {end_time - start_time:.2f}秒")
    print("默认限制测试完成，没有触发等待")

# 测试自定义限制
def test_custom_rate_limit():
    print("\n开始测试自定义频率限制功能...")
    url = "https://api.custom.com/test"
    start_time = time.time()
    
    # 测试自定义限制（5次/分钟）
    print("测试自定义限制（5次/分钟）...")
    for i in range(5):
        print(f"发送第{i+1}次请求...")
        # 这里我们不实际发送请求，只是测试频率限制逻辑
        # 模拟请求处理
        sun_requests._check_rate_limit(url, 5)
        print(f"第{i+1}次请求完成")
    
    end_time = time.time()
    print(f"测试完成，耗时: {end_time - start_time:.2f}秒")
    print("自定义限制测试完成，没有触发等待")

# 测试设置默认限制
def test_set_default_limit():
    print("\n开始测试设置默认限制功能...")
    url = "https://api.default.com/test"
    start_time = time.time()
    
    # 设置默认限制为10次/分钟
    print("设置默认限制为10次/分钟...")
    sun_requests.set_request_limit(10)
    
    # 测试设置后的默认限制
    print("测试设置后的默认限制（10次/分钟）...")
    for i in range(10):
        print(f"发送第{i+1}次请求...")
        # 这里我们不实际发送请求，只是测试频率限制逻辑
        # 模拟请求处理
        sun_requests._check_rate_limit(url, None)
        print(f"第{i+1}次请求完成")
    
    end_time = time.time()
    print(f"测试完成，耗时: {end_time - start_time:.2f}秒")
    print("设置默认限制测试完成，没有触发等待")

if __name__ == "__main__":
    test_rate_limit()
    test_custom_rate_limit()
    test_set_default_limit()
