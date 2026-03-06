#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试频率限制功能
"""
import time
from adata.common.utils.sunrequests import sun_requests, set_domain_rate_limit, get_rate_limit_status, set_default_rate_limit

def test_rate_limit():
    print("=== 测试频率限制功能 ===")
    
    # 测试1: 基本频率限制
    print("\n1. 测试基本频率限制 (默认30次/分钟)")
    test_url = "https://httpbin.org/get"
    
    start_time = time.time()
    for i in range(5):
        try:
            response = sun_requests.request('get', test_url)
            status = get_rate_limit_status('httpbin.org')
            print(f"请求 {i+1}: 状态码 {response.status_code}, 剩余请求数: {status['remaining_requests']}")
        except Exception as e:
            print(f"请求 {i+1} 失败: {e}")
    
    # 测试2: 自定义频率限制
    print("\n2. 测试自定义频率限制 (5次/分钟)")
    set_domain_rate_limit('httpbin.org', 5)
    
    for i in range(3):
        try:
            response = sun_requests.request('get', test_url)
            status = get_rate_limit_status('httpbin.org')
            print(f"请求 {i+1}: 状态码 {response.status_code}, 剩余请求数: {status['remaining_requests']}")
        except Exception as e:
            print(f"请求 {i+1} 失败: {e}")
    
    # 测试3: 单次请求自定义限制
    print("\n3. 测试单次请求自定义限制 (2次/分钟)")
    try:
        response = sun_requests.request('get', test_url, rate_limit=2)
        status = get_rate_limit_status('httpbin.org')
        print(f"自定义限制请求: 状态码 {response.status_code}, 限制: {status['limit_per_minute']}/分钟")
    except Exception as e:
        print(f"自定义限制请求失败: {e}")
    
    # 测试4: 获取状态信息
    print("\n4. 测试状态查询功能")
    status = get_rate_limit_status('httpbin.org')
    print(f"域名状态: {status}")
    
    print(f"\n总耗时: {time.time() - start_time:.2f}秒")

if __name__ == "__main__":
    test_rate_limit()