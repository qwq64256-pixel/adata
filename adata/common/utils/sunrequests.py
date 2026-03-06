# -*- coding: utf-8 -*-
"""
代理:https://jahttp.zhimaruanjian.com/getapi/

@desc: adata 请求工具类
@author: 1nchaos
@time:2023/3/30
@log: 封装请求次数
"""

import threading
import time
from urllib.parse import urlparse
from collections import defaultdict, deque

import requests


class SunProxy(object):
    _data = {}
    _instance_lock = threading.Lock()

    def __init__(self):
        pass

    def __new__(cls, *args, **kwargs):
        if not hasattr(SunProxy, "_instance") or SunProxy._instance is None:
            with SunProxy._instance_lock:
                if not hasattr(SunProxy, "_instance") or SunProxy._instance is None:
                    SunProxy._instance = object.__new__(cls)
        return SunProxy._instance

    @classmethod
    def set(cls, key, value):
        cls._data[key] = value

    @classmethod
    def get(cls, key):
        return cls._data.get(key)

    @classmethod
    def delete(cls, key):
        if key in cls._data:
            del cls._data[key]


class SunRateLimiter(object):
    _instance = None
    _instance_lock = threading.Lock()
    
    def __new__(cls, *args, **kwargs):
        if not hasattr(SunRateLimiter, "_instance") or SunRateLimiter._instance is None:
            with SunRateLimiter._instance_lock:
                if not hasattr(SunRateLimiter, "_instance") or SunRateLimiter._instance is None:
                    SunRateLimiter._instance = object.__new__(cls)
                    SunRateLimiter._instance._initialized = False
        return SunRateLimiter._instance
    
    def __init__(self):
        if not self._initialized:
            self._rate_limits = {}  # 存储每个域名的限制配置
            self._request_history = defaultdict(deque)  # 存储每个域名的请求历史
            self._default_limit = 30  # 默认每分钟30次请求
            self._time_window = 60  # 时间窗口60秒
            self._lock = threading.Lock()
            self._initialized = True
    
    def set_rate_limit(self, domain, limit_per_minute=None):
        """设置特定域名的频率限制"""
        if limit_per_minute is None:
            limit_per_minute = self._default_limit
        with self._lock:
            self._rate_limits[domain] = limit_per_minute
    
    def get_rate_limit(self, domain):
        """获取域名的频率限制"""
        return self._rate_limits.get(domain, self._default_limit)
    
    def check_rate_limit(self, domain):
        """检查是否超过频率限制"""
        with self._lock:
            now = time.time()
            limit = self.get_rate_limit(domain)
            
            # 清理过期的请求记录
            while self._request_history[domain] and self._request_history[domain][0] < now - self._time_window:
                self._request_history[domain].popleft()
            
            # 检查当前请求数是否超过限制
            if len(self._request_history[domain]) >= limit:
                # 计算需要等待的时间
                oldest_request = self._request_history[domain][0]
                wait_time = self._time_window - (now - oldest_request)
                return False, wait_time
            
            # 记录当前请求
            self._request_history[domain].append(now)
            return True, 0
    
    def wait_if_needed(self, domain):
        """如果需要等待，则阻塞直到可以发送请求"""
        can_proceed, wait_time = self.check_rate_limit(domain)
        if not can_proceed:
            time.sleep(wait_time)
            # 递归检查，确保等待足够时间
            return self.wait_if_needed(domain)
        return True
class SunRequests(object):
    def __init__(self, sun_proxy: SunProxy = None) -> None:
        super().__init__()
        self.sun_proxy = sun_proxy
        self.rate_limiter = SunRateLimiter()

    def request(self, method='get', url=None, times=3, retry_wait_time=1588, proxies=None, wait_time=None, rate_limit=None, **kwargs):
        """
        简单封装的请求，参考requests，增加循环次数和次数之间的等待时间
        :param rate_limit: 频率限制（每分钟请求数），为None时使用默认值30次/分钟
        :param proxies: 代理配置
        :param method: 请求方法： get；post
        :param url: url
        :param times: 次数，int
        :param retry_wait_time: 重试等待时间，毫秒
        :param wait_time: 等待时间：毫秒；表示每个请求的间隔时间，在请求之前等待sleep，主要用于防止请求太频繁的限制。
        :param kwargs: 其它 requests 参数，用法相同
        :return: res
        """
        # 1. 频率限制检查
        if url:
            domain = urlparse(url).netloc
            if rate_limit is not None:
                self.rate_limiter.set_rate_limit(domain, rate_limit)
            self.rate_limiter.wait_if_needed(domain)
        
        # 2. 获取设置代理
        proxies = self.__get_proxies(proxies)
        # 3. 请求数据结果
        res = None
        for i in range(times):
            if wait_time:
                time.sleep(wait_time / 1000)
            res = requests.request(method=method, url=url, proxies=proxies, **kwargs)
            if res.status_code in (200, 404):
                return res
            time.sleep(retry_wait_time / 1000)
            if i == times - 1:
                return res
        return res

    def __get_proxies(self, proxies):
        """
        获取代理配置
        """
        if proxies is None:
            proxies = {}
        is_proxy = SunProxy.get('is_proxy')
        ip = SunProxy.get('ip')
        proxy_url = SunProxy.get('proxy_url')
        if not ip and is_proxy and proxy_url:
            ip = requests.get(url=proxy_url).text.replace('\r\n', '') \
                .replace('\r', '').replace('\n', '').replace('\t', '')
        if is_proxy and ip:
            proxies = {'https': f"http://{ip}", 'http': f"http://{ip}"}
        return proxies


sun_requests = SunRequests()


def set_domain_rate_limit(domain, limit_per_minute):
    """
    设置特定域名的频率限制
    :param domain: 域名，如 'finance.sina.com.cn'
    :param limit_per_minute: 每分钟请求数限制
    """
    sun_requests.rate_limiter.set_rate_limit(domain, limit_per_minute)


def set_default_rate_limit(limit_per_minute):
    """
    设置默认的频率限制
    :param limit_per_minute: 默认每分钟请求数限制
    """
    sun_requests.rate_limiter._default_limit = limit_per_minute


def get_rate_limit_status(domain):
    """
    获取指定域名的频率限制状态
    :param domain: 域名
    :return: dict 包含限制数和当前周期内已请求数
    """
    limiter = sun_requests.rate_limiter
    limit = limiter.get_rate_limit(domain)
    current_count = len(limiter._request_history.get(domain, []))
    return {
        'domain': domain,
        'limit_per_minute': limit,
        'current_requests': current_count,
        'remaining_requests': max(0, limit - current_count)
    }
