import requests
import json
import time
import threading
import os
from datetime import datetime

class StableBilibiliDanmu:
    """稳定版弹幕获取（使用轮询API）"""
    
    def __init__(self, room_id):
        self.room_id = str(room_id)
        self.running = False
        self.last_danmus = set()  # 用于去重
        
        # 创建保存目录
        self.save_dir = os.path.join(os.getcwd(), "danmu_records")
        os.makedirs(self.save_dir, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.filename = os.path.join(self.save_dir, f"danmu_{self.room_id}.txt")
        
        print(f"弹幕保存目录: {self.save_dir}")
        print(f"弹幕文件: {os.path.basename(self.filename)}")
        
        # 初始化文件
        with open(self.filename, 'w', encoding='utf-8') as f:
            f.write(f"B站直播间弹幕记录\n")
            f.write(f"直播间ID: {self.room_id}\n")
            f.write(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n")
    
    def get_danmu_history(self):
        """获取弹幕历史 - 带完整错误处理"""
        url = "https://api.live.bilibili.com/xlive/web-room/v1/dM/gethistory"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': f'https://live.bilibili.com/{self.room_id}',
            'Origin': 'https://live.bilibili.com',
        }
        params = {'roomid': self.room_id}
        
        try:
            response = requests.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('code') == 0 and 'room' in data.get('data', {}):
                    return data['data']['room']
                else:
                    print(f"API返回错误: {data.get('code')} - {data.get('message', '未知错误')}")
            else:
                print(f"HTTP错误: {response.status_code}")
                
        except requests.exceptions.Timeout:
            print("请求超时")
        except requests.exceptions.ConnectionError:
            print("网络连接错误")
        except json.JSONDecodeError:
            print("响应不是有效的JSON格式")
        except Exception as e:
            print(f"获取弹幕失败: {e}")
            
        return []


    def get_danmu_and_gift_history(self):
        """同时获取弹幕和礼物历史 - 修改后的主要方法"""
        # 获取弹幕（原有的）
        danmus = self.get_danmu_history()
        
        # 返回合并的结果
        return  danmus
    
    def save_danmu(self, danmu_list):
        """保存弹幕到文件"""
        if not danmu_list:
            return 0
            
        new_count = 0
        for danmu in danmu_list:
            # 创建唯一标识用于去重（区分弹幕和礼物）
            if danmu.get('type') == 'gift':
                danmu_id = f"gift_{danmu.get('nickname')}_{danmu.get('text')}_{danmu.get('timeline')}"
            else:
                danmu_id = f"{danmu.get('nickname', '未知用户')}_{danmu.get('text', '')}_{danmu.get('timeline', '')}"
            
            if danmu_id not in self.last_danmus:
                self.last_danmus.add(danmu_id)
                new_count += 1
                
                timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
                username = danmu.get('nickname', '未知用户')
                text = danmu.get('text', '')
                if "111" in text and "[111]" not in text:
                    text += "[111]"
                if "222" in text and "[222]" not in text:
                    text += "[222]"
                if "333" in text and "[333]" not in text:
                    text += "[333]"
                if "落衫" in text and "[ls]" not in text:
                    text += "[ls]"
                
                line = f"[{timestamp}] {username}: {text}\n"
                
                with open(self.filename, "a", encoding="utf-8") as f:
                    f.write(line)
                
                print(f"{timestamp} - {username}: {text}")
        
        return new_count
    
    def monitor_loop(self):
        """监控循环"""
        print(f"开始监控直播间 {self.room_id}")
        print(f"弹幕保存到: {self.filename}")
        print("按 Ctrl+C 停止监控\n")
        
        error_count = 0
        max_errors = 5
        
        while self.running and error_count < max_errors:
            try:
                danmus = self.get_danmu_and_gift_history()
                
                if danmus is not None:  # 确保不是None
                    new_count = self.save_danmu(danmus)
                    
                    if new_count > 0:
                        print(f"✅ 新增 {new_count} 条弹幕")
                        error_count = 0  # 重置错误计数
                    else:
                        print("⏳ 等待新弹幕...")
                else:
                    error_count += 1
                    print(f"⚠️ 获取弹幕失败，错误计数: {error_count}/{max_errors}")
                
                # 等待间隔
                time.sleep(3)  # 3秒一次，避免请求过于频繁
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                error_count += 1
                print(f"❌ 监控出错: {e} ({error_count}/{max_errors})")
                time.sleep(10)  # 出错后等待时间长一些
        
        if error_count >= max_errors:
            print("错误次数过多，自动停止监控")
    
    def start(self):
        """开始监控"""
        self.running = True
        self.monitor_loop()
    
    def stop(self):
        """停止监控"""
        self.running = False
        print("\n监控已停止")
        
        # 写入结束时间
        with open(self.filename, 'a', encoding='utf-8') as f:
            f.write(f"\n结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n")

# 使用示例
if __name__ == "__main__":
    room_id = "1864386938"
    
    print("=" * 50)
    print("B站弹幕监控工具（稳定版）")
    print("=" * 50)
    
    monitor = StableBilibiliDanmu(room_id)
    
    try:
        monitor.start()
    except KeyboardInterrupt:
        monitor.stop()
    except Exception as e:
        print(f"程序异常: {e}")
        monitor.stop()