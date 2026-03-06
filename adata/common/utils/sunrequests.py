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
import urllib.parse

import requests


class SunProxy(object):
    _data = {}
    _instance_lock = threading.Lock()

    def __init__(self):
        pass

    def __new__(cls, *args, **kwargs):
        if not hasattr(SunProxy, "_instance"):
            with SunProxy._instance_lock:
                if not hasattr(SunProxy, "_instance"):
                    SunProxy._instance = object.__new__(cls)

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


class SunRequests(object):
    # 存储每个域名的请求次数和时间戳 {domain: (count, timestamp)}
    _domain_requests = {}
    _domain_lock = threading.Lock()
    # 默认每分钟请求限制
    _default_request_limit = 30

    def __init__(self, sun_proxy: SunProxy = None) -> None:
        super().__init__()
        self.sun_proxy = sun_proxy

    def set_request_limit(self, limit):
        """
        设置默认的请求限制次数
        :param limit: 每分钟请求次数限制
        """
        SunRequests._default_request_limit = limit

    def request(self, method='get', url=None, times=3, retry_wait_time=1588, proxies=None, wait_time=None, request_limit=None, **kwargs):
        """
        简单封装的请求，参考requests，增加循环次数和次数之间的等待时间
        :param proxies: 代理配置
        :param method: 请求方法： get；post
        :param url: url
        :param times: 次数，int
        :param retry_wait_time: 重试等待时间，毫秒
        :param wait_time: 等待时间：毫秒；表示每个请求的间隔时间，在请求之前等待sleep，主要用于防止请求太频繁的限制。
        :param request_limit: 每分钟请求次数限制，None则使用默认值
        :param kwargs: 其它 requests 参数，用法相同
        :return: res
        """
        # 1. 频率限制检查
        self._check_rate_limit(url, request_limit)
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

    def _check_rate_limit(self, url, request_limit):
        """
        检查并限制请求频率
        :param url: 请求的URL
        :param request_limit: 每分钟请求次数限制
        """
        # 解析域名
        parsed_url = urllib.parse.urlparse(url)
        domain = parsed_url.netloc
        
        # 使用默认限制或自定义限制
        limit = request_limit if request_limit is not None else SunRequests._default_request_limit
        
        with SunRequests._domain_lock:
            # 获取当前时间戳（分钟级）
            current_minute = int(time.time() / 60)
            
            # 检查域名是否在记录中
            if domain in SunRequests._domain_requests:
                last_count, last_minute = SunRequests._domain_requests[domain]
                
                # 如果是新的一分钟，重置计数
                if last_minute != current_minute:
                    SunRequests._domain_requests[domain] = (1, current_minute)
                else:
                    # 检查是否超过限制
                    if last_count >= limit:
                        # 等待到下一分钟
                        time.sleep(60 - (time.time() % 60))
                        # 重置计数
                        SunRequests._domain_requests[domain] = (1, int(time.time() / 60))
                    else:
                        # 增加计数
                        SunRequests._domain_requests[domain] = (last_count + 1, current_minute)
            else:
                # 新域名，初始化计数
                SunRequests._domain_requests[domain] = (1, current_minute)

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
