#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试股票数据接口的频率限制
"""
import time
from adata.common.utils.sunrequests import get_rate_limit_status, set_domain_rate_limit
from adata.stock.market.stock_market import StockMarket

def test_stock_rate_limit():
    print("=== 测试股票数据接口频率限制 ===")
    
    # 设置新浪财经的频率限制为10次/分钟
    set_domain_rate_limit('finance.sina.com.cn', 10)
    
    stock_market = StockMarket()
    
    print("测试获取股票行情数据 (东方财富)...")
    for i in range(3):
        try:
            # 获取平安银行股票数据
            df = stock_market.get_market(stock_code='000001', k_type=1)
            status = get_rate_limit_status('push2his.eastmoney.com')  # 东方财富域名
            print(f"请求 {i+1}: 数据行数 {len(df) if df is not None else 0}, 剩余请求数: {status['remaining_requests']}")
            time.sleep(1)  # 稍作间隔
        except Exception as e:
            print(f"请求 {i+1} 失败: {e}")
    
    print(f"\n东方财富域名状态: {get_rate_limit_status('push2his.eastmoney.com')}")

if __name__ == "__main__":
    test_stock_rate_limit()