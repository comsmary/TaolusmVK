#!/usr/bin/env python3
"""
VK视频下载器核心模块 - 整合版

包含所有核心功能：
- VK视频下载（默认最高画质）
- URL验证和转换
- 增强的可视化进度条
- yt-dlp集成
- 错误处理和重试机制
"""

import re
import os
import sys
import json
import time
import random
import subprocess
from urllib.parse import urlparse
from typing import Dict, List, Optional, Tuple
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class VKVideoError(Exception):
    """VK视频下载器自定义异常"""
    pass


class VideoNotFoundError(VKVideoError):
    """视频未找到异常"""
    pass


class VideoAccessDeniedError(VKVideoError):
    """视频访问被拒绝异常"""
    pass


class NetworkError(VKVideoError):
    """网络错误异常"""
    pass


class ProgressBar:
    """增强的可视化进度条"""
    
    def __init__(self, total_size: int = 0, width: int = 50):
        self.total_size = total_size
        self.width = width
        self.downloaded = 0
        self.start_time = time.time()
        self.last_update = 0
        
    def update(self, downloaded: int):
        """更新进度"""
        self.downloaded = downloaded
        current_time = time.time()
        
        # 限制更新频率（每0.1秒更新一次）
        if current_time - self.last_update < 0.1:
            return
        
        self.last_update = current_time
        self._display()
    
    def _display(self):
        """显示进度条"""
        elapsed = time.time() - self.start_time
        
        if self.total_size > 0:
            progress = (self.downloaded / self.total_size) * 100
            
            # 计算速度
            speed = self.downloaded / elapsed / 1024 / 1024 if elapsed > 0 else 0
            
            # 估算剩余时间
            if speed > 0 and progress < 100:
                remaining_bytes = self.total_size - self.downloaded
                eta_seconds = remaining_bytes / (speed * 1024 * 1024)
                eta_str = self._format_time(eta_seconds)
            else:
                eta_str = "00:00"
            
            # 创建可视化进度条
            filled_length = int(self.width * progress / 100)
            bar = '█' * filled_length + '░' * (self.width - filled_length)
            
            # 格式化大小
            downloaded_mb = self.downloaded / 1024 / 1024
            total_mb = self.total_size / 1024 / 1024
            
            # 显示完整进度信息
            print(f"\r🎬 [{bar}] {progress:.1f}% | "
                  f"{downloaded_mb:.1f}/{total_mb:.1f}MB | "
                  f"{speed:.1f}MB/s | ETA: {eta_str}", end='', flush=True)
        else:
            # 未知大小的情况
            downloaded_mb = self.downloaded / 1024 / 1024
            speed = self.downloaded / elapsed / 1024 / 1024 if elapsed > 0 else 0
            
            # 简单的动画效果
            animation = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
            frame = animation[int(time.time() * 10) % len(animation)]
            
            print(f"\r{frame} 下载中: {downloaded_mb:.1f}MB | {speed:.1f}MB/s", end='', flush=True)
    
    def _format_time(self, seconds: float) -> str:
        """格式化时间"""
        if seconds < 0:
            return "00:00"
        
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"
    
    def finish(self):
        """完成进度显示"""
        print()  # 换行


class VKURLTools:
    """VK URL工具类"""
    
    def __init__(self):
        self.url_patterns = [
            r'https?://vkvideo\.ru/video(-?\d+)_(\d+)',
            r'https?://vk\.com/video(-?\d+)_(\d+)',
            r'https?://m\.vk\.com/video(-?\d+)_(\d+)',
            r'video(-?\d+)_(\d+)',
        ]
    
    def extract_video_id(self, url: str) -> Optional[Tuple[str, str]]:
        """从VK URL中提取视频ID"""
        for pattern in self.url_patterns:
            match = re.search(pattern, url)
            if match:
                return match.groups()
        return None
    
    def validate_url(self, url: str) -> bool:
        """验证VK视频URL是否有效"""
        return self.extract_video_id(url) is not None
    
    def convert_url_formats(self, url: str) -> Optional[Dict[str, str]]:
        """将VK视频URL转换为不同格式"""
        video_ids = self.extract_video_id(url)
        if not video_ids:
            return None
        
        owner_id, video_id = video_ids
        
        formats = {
            'vkvideo': f"https://vkvideo.ru/video{owner_id}_{video_id}",
            'vk_desktop': f"https://vk.com/video{owner_id}_{video_id}",
            'vk_mobile': f"https://m.vk.com/video{owner_id}_{video_id}",
            'embed': f"https://vkvideo.ru/video_ext.php?oid={owner_id}&id={video_id}",
            'embed_hd': f"https://vkvideo.ru/video_ext.php?oid={owner_id}&id={video_id}&hash=&hd=1",
            'api_format': f"video{owner_id}_{video_id}",
        }
        
        return formats
    
    def get_video_info(self, url: str) -> Optional[Dict]:
        """获取视频基本信息"""
        video_ids = self.extract_video_id(url)
        if not video_ids:
            return None
        
        owner_id, video_id = video_ids
        
        return {
            'owner_id': owner_id,
            'video_id': video_id,
            'full_id': f"{owner_id}_{video_id}",
            'is_user_video': not owner_id.startswith('-'),
            'is_group_video': owner_id.startswith('-'),
            'original_url': url,
        }
    
    def generate_download_commands(self, url: str) -> Optional[Dict[str, str]]:
        """生成下载命令"""
        if not self.validate_url(url):
            return None
        
        formats = self.convert_url_formats(url)
        if not formats:
            return None
        
        commands = {
            'yt-dlp_best': f'yt-dlp "{formats["vkvideo"]}"',
            'yt-dlp_720p': f'yt-dlp -f "best[height<=720]" "{formats["vkvideo"]}"',
            'yt-dlp_480p': f'yt-dlp -f "best[height<=480]" "{formats["vkvideo"]}"',
            'yt-dlp_list_formats': f'yt-dlp -F "{formats["vkvideo"]}"',
            'youtube-dl': f'youtube-dl "{formats["vkvideo"]}"',
        }
        
        return commands


class VKVideoDownloader:
    """VK视频下载器主类 - 增强版"""
    
    def __init__(self, timeout: int = 30):
        """初始化下载器"""
        self.timeout = timeout
        self.session = self._create_session()
        self.url_tools = VKURLTools()
        
        # 质量优先级（从高到低）- 默认选择最高质量
        self.quality_priority = ['2160', '1440', '1080', '720', '480', '360', '240']
        
        # 用户代理，模拟浏览器
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        }
    
    def _create_session(self) -> requests.Session:
        """创建带重试机制的会话"""
        session = requests.Session()
        
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def download_with_ytdlp(self, url: str, output_path: str = None, quality: str = None) -> str:
        """使用yt-dlp下载视频（推荐方法）"""
        print(f"🎬 使用yt-dlp下载: {url}")
        
        # 验证URL
        if not self.url_tools.validate_url(url):
            raise VKVideoError(f"无效的VK视频URL: {url}")
        
        # 构建yt-dlp命令
        cmd = ['yt-dlp']
        
        # 质量选择 - 默认最高质量
        if quality:
            if quality.isdigit():
                cmd.extend(['-f', f'best[height<={quality}]'])
            else:
                cmd.extend(['-f', quality])
        else:
            # 默认选择最高质量
            cmd.extend(['-f', 'best'])
        
        # 输出文件名
        if output_path:
            cmd.extend(['-o', output_path])
        else:
            # 自动生成文件名
            video_info = self.url_tools.get_video_info(url)
            if video_info:
                filename = f"VK_Video_{video_info['full_id']}.%(ext)s"
                cmd.extend(['-o', filename])
        
        # 添加进度钩子
        cmd.extend(['--newline'])  # 每行显示进度
        
        # URL
        cmd.append(url)
        
        try:
            print(f"📋 执行命令: {' '.join(cmd)}")
            
            # 执行yt-dlp
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                universal_newlines=True
            )
            
            # 实时显示输出
            output_lines = []
            while True:
                line = process.stdout.readline()
                if not line and process.poll() is not None:
                    break
                
                if line:
                    line = line.strip()
                    output_lines.append(line)
                    
                    # 显示重要信息
                    if '[download]' in line:
                        print(f"📥 {line}")
                    elif 'ERROR' in line:
                        print(f"❌ {line}")
                    elif line.startswith('['):
                        print(f"ℹ️  {line}")
            
            # 等待进程完成
            return_code = process.wait()
            
            if return_code == 0:
                print("✅ yt-dlp下载完成!")
                
                # 尝试找到下载的文件
                for line in reversed(output_lines):
                    if 'has already been downloaded' in line or 'Destination:' in line:
                        # 提取文件名
                        if 'Destination:' in line:
                            filename = line.split('Destination:')[1].strip()
                            return filename
                
                # 如果没有找到具体文件名，返回默认模式
                video_info = self.url_tools.get_video_info(url)
                if video_info:
                    return f"VK_Video_{video_info['full_id']}"
                return "downloaded_video"
            else:
                error_msg = '\n'.join([line for line in output_lines if 'ERROR' in line])
                raise VKVideoError(f"yt-dlp下载失败 (返回码: {return_code}): {error_msg}")
                
        except FileNotFoundError:
            raise VKVideoError("yt-dlp未安装。请运行: pip install yt-dlp")
        except Exception as e:
            raise VKVideoError(f"yt-dlp下载失败: {e}")
    
    def download_video(self, url: str, output_path: str = None, quality: str = None, use_ytdlp: bool = True) -> str:
        """
        下载视频 - 统一接口
        
        Args:
            url: VK视频URL
            output_path: 输出文件路径（可选）
            quality: 指定质量（可选，默认最高质量）
            use_ytdlp: 是否使用yt-dlp（推荐）
            
        Returns:
            下载的文件路径
        """
        if use_ytdlp:
            return self.download_with_ytdlp(url, output_path, quality)
        else:
            # 备用方法（可能受限）
            return self._download_direct(url, output_path, quality)
    
    def _download_direct(self, url: str, output_path: str = None, quality: str = None) -> str:
        """直接下载方法（备用，可能受限）"""
        print("⚠️  使用直接下载方法（可能受VK反机器人保护限制）")
        print("💡 建议使用yt-dlp方法以获得更好的成功率")
        
        # 这里可以保留原有的直接下载逻辑作为备用
        raise VKVideoError("直接下载方法当前受限，请使用yt-dlp方法")
    
    def get_available_formats(self, url: str) -> List[Dict]:
        """获取可用的视频格式"""
        if not self.url_tools.validate_url(url):
            raise VKVideoError(f"无效的VK视频URL: {url}")
        
        try:
            cmd = ['yt-dlp', '-F', url]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                formats = []
                lines = result.stdout.split('\n')
                
                for line in lines:
                    if 'mp4' in line or 'webm' in line:
                        # 解析格式信息
                        parts = line.split()
                        if len(parts) >= 3:
                            formats.append({
                                'format_id': parts[0],
                                'ext': parts[1] if len(parts) > 1 else 'unknown',
                                'resolution': parts[2] if len(parts) > 2 else 'unknown',
                                'description': line.strip()
                            })
                
                return formats
            else:
                raise VKVideoError(f"获取格式失败: {result.stderr}")
                
        except FileNotFoundError:
            raise VKVideoError("yt-dlp未安装。请运行: pip install yt-dlp")
        except Exception as e:
            raise VKVideoError(f"获取格式失败: {e}")


def format_file_size(size_bytes: int) -> str:
    """格式化文件大小"""
    if size_bytes == 0:
        return "0B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f}{size_names[i]}"


def check_ytdlp_available() -> bool:
    """检查yt-dlp是否可用"""
    try:
        result = subprocess.run(['yt-dlp', '--version'], 
                              capture_output=True, text=True, timeout=10)
        return result.returncode == 0
    except:
        return False


def install_ytdlp() -> bool:
    """安装yt-dlp"""
    try:
        print("📦 正在安装yt-dlp...")
        result = subprocess.run([sys.executable, '-m', 'pip', 'install', 'yt-dlp'],
                              capture_output=True, text=True)

        if result.returncode == 0:
            print("✅ yt-dlp安装成功!")
            return True
        else:
            print(f"❌ yt-dlp安装失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ yt-dlp安装异常: {e}")
        return False


# 主程序入口（如果直接运行此文件）
if __name__ == '__main__':
    print("🔧 VK视频下载器核心模块")
    print("请使用 vk_downloader.py 作为主程序入口")
