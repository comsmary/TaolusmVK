#!/usr/bin/env python3
"""
VK URL工具集 - 实用的VK视频URL处理工具

包含URL验证、转换、批量处理等功能
"""

import re
import sys
import json
import argparse
from typing import Dict, List, Optional, Tuple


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
        """
        从VK URL中提取视频ID
        
        Args:
            url: VK视频URL
            
        Returns:
            (owner_id, video_id) 或 None
        """
        for pattern in self.url_patterns:
            match = re.search(pattern, url)
            if match:
                return match.groups()
        return None
    
    def validate_url(self, url: str) -> bool:
        """
        验证VK视频URL是否有效
        
        Args:
            url: 要验证的URL
            
        Returns:
            True if valid, False otherwise
        """
        return self.extract_video_id(url) is not None
    
    def convert_url_formats(self, url: str) -> Optional[Dict[str, str]]:
        """
        将VK视频URL转换为不同格式
        
        Args:
            url: 原始VK视频URL
            
        Returns:
            包含不同格式URL的字典，或None如果URL无效
        """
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
        """
        获取视频基本信息
        
        Args:
            url: VK视频URL
            
        Returns:
            包含视频信息的字典
        """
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
    
    def batch_process_urls(self, urls: List[str]) -> List[Dict]:
        """
        批量处理VK视频URL
        
        Args:
            urls: URL列表
            
        Returns:
            处理结果列表
        """
        results = []
        
        for i, url in enumerate(urls, 1):
            print(f"处理 {i}/{len(urls)}: {url}")
            
            result = {
                'index': i,
                'original_url': url,
                'is_valid': False,
                'info': None,
                'formats': None,
                'error': None
            }
            
            try:
                if self.validate_url(url):
                    result['is_valid'] = True
                    result['info'] = self.get_video_info(url)
                    result['formats'] = self.convert_url_formats(url)
                else:
                    result['error'] = "无效的VK视频URL格式"
            
            except Exception as e:
                result['error'] = str(e)
            
            results.append(result)
        
        return results
    
    def generate_download_commands(self, url: str) -> Optional[Dict[str, str]]:
        """
        生成下载命令
        
        Args:
            url: VK视频URL
            
        Returns:
            包含不同工具下载命令的字典
        """
        if not self.validate_url(url):
            return None
        
        formats = self.convert_url_formats(url)
        if not formats:
            return None
        
        commands = {
            'yt-dlp': f'yt-dlp "{formats["vkvideo"]}"',
            'yt-dlp_720p': f'yt-dlp -f "best[height<=720]" "{formats["vkvideo"]}"',
            'yt-dlp_list_formats': f'yt-dlp -F "{formats["vkvideo"]}"',
            'youtube-dl': f'youtube-dl "{formats["vkvideo"]}"',
            'wget_embed': f'wget "{formats["embed"]}"',
            'curl_embed': f'curl -O "{formats["embed"]}"',
        }
        
        return commands


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='VK视频URL工具集',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python vk_url_tools.py validate https://vkvideo.ru/video881172306_456239120
  python vk_url_tools.py convert https://vkvideo.ru/video881172306_456239120
  python vk_url_tools.py info https://vkvideo.ru/video881172306_456239120
  python vk_url_tools.py commands https://vkvideo.ru/video881172306_456239120
  python vk_url_tools.py batch urls.txt
        """
    )
    
    parser.add_argument('action', choices=['validate', 'convert', 'info', 'commands', 'batch'],
                       help='要执行的操作')
    parser.add_argument('input', help='VK视频URL或文件路径（用于batch操作）')
    parser.add_argument('--format', choices=['json', 'text'], default='text',
                       help='输出格式')
    
    args = parser.parse_args()
    
    tools = VKURLTools()
    
    try:
        if args.action == 'validate':
            # 验证URL
            is_valid = tools.validate_url(args.input)
            
            if args.format == 'json':
                print(json.dumps({'url': args.input, 'is_valid': is_valid}, indent=2))
            else:
                status = "✅ 有效" if is_valid else "❌ 无效"
                print(f"URL验证结果: {status}")
                print(f"URL: {args.input}")
        
        elif args.action == 'convert':
            # 转换URL格式
            formats = tools.convert_url_formats(args.input)
            
            if args.format == 'json':
                print(json.dumps(formats, indent=2))
            else:
                if formats:
                    print("🔄 URL格式转换:")
                    print(f"原始URL: {args.input}")
                    print("\n可用格式:")
                    for name, url in formats.items():
                        print(f"  {name:12}: {url}")
                else:
                    print("❌ 无效的VK视频URL")
        
        elif args.action == 'info':
            # 获取视频信息
            info = tools.get_video_info(args.input)
            
            if args.format == 'json':
                print(json.dumps(info, indent=2))
            else:
                if info:
                    print("📺 视频信息:")
                    print(f"  所有者ID: {info['owner_id']}")
                    print(f"  视频ID: {info['video_id']}")
                    print(f"  完整ID: {info['full_id']}")
                    print(f"  类型: {'用户视频' if info['is_user_video'] else '群组视频'}")
                    print(f"  原始URL: {info['original_url']}")
                else:
                    print("❌ 无效的VK视频URL")
        
        elif args.action == 'commands':
            # 生成下载命令
            commands = tools.generate_download_commands(args.input)
            
            if args.format == 'json':
                print(json.dumps(commands, indent=2))
            else:
                if commands:
                    print("💻 推荐下载命令:")
                    print(f"URL: {args.input}")
                    print("\n可用命令:")
                    for name, command in commands.items():
                        print(f"  {name:20}: {command}")
                    
                    print("\n📋 使用说明:")
                    print("1. 安装yt-dlp: pip install yt-dlp")
                    print("2. 复制上面的命令到终端执行")
                    print("3. yt-dlp是最推荐的工具")
                else:
                    print("❌ 无效的VK视频URL")
        
        elif args.action == 'batch':
            # 批量处理
            try:
                with open(args.input, 'r', encoding='utf-8') as f:
                    urls = [line.strip() for line in f if line.strip()]
            except FileNotFoundError:
                print(f"❌ 文件不存在: {args.input}")
                return
            
            print(f"📋 批量处理 {len(urls)} 个URL...")
            results = tools.batch_process_urls(urls)
            
            if args.format == 'json':
                print(json.dumps(results, indent=2, ensure_ascii=False))
            else:
                valid_count = sum(1 for r in results if r['is_valid'])
                invalid_count = len(results) - valid_count
                
                print(f"\n📊 处理结果:")
                print(f"  总计: {len(results)} 个URL")
                print(f"  有效: {valid_count} 个")
                print(f"  无效: {invalid_count} 个")
                
                if invalid_count > 0:
                    print(f"\n❌ 无效的URL:")
                    for result in results:
                        if not result['is_valid']:
                            print(f"  {result['index']}: {result['original_url']}")
                            if result['error']:
                                print(f"     错误: {result['error']}")
                
                # 生成有效URL的下载命令
                valid_urls = [r for r in results if r['is_valid']]
                if valid_urls:
                    print(f"\n💻 批量下载命令 (yt-dlp):")
                    for result in valid_urls:
                        vkvideo_url = result['formats']['vkvideo']
                        print(f'yt-dlp "{vkvideo_url}"')
    
    except KeyboardInterrupt:
        print("\n👋 用户取消操作")
    except Exception as e:
        print(f"❌ 错误: {e}")


if __name__ == '__main__':
    main()
