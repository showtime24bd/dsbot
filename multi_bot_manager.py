import json
import time
import threading
import requests
from websocket._core import create_connection

class BotInstance:
    """Manages a single Discord bot instance with its own WebSocket connection"""
    
    def __init__(self, token, instance_id, guild_id, channel_id, self_mute, self_deaf, status, message_handler):
        self.token = token
        self.instance_id = instance_id
        self.guild_id = guild_id
        self.channel_id = channel_id
        self.self_mute = self_mute
        self.self_deaf = self_deaf
        self.status = status
        self.message_handler = message_handler
        
        self.ws = None
        self.heartbeat_interval = None
        self.last_sequence = None
        self.current_voice_channel = None
        self.headers = {"Authorization": token, "Content-Type": "application/json"}
        
        self.username = "Unknown"
        self.userid = "Unknown"
        self.running = False
        
        self.validate_token()
    
    def validate_token(self):
        """Validate token and get user info"""
        try:
            validate = requests.get('https://discord.com/api/v9/users/@me', headers=self.headers)
            if validate.status_code != 200:
                print(f"[BOT {self.instance_id}] ❌ Invalid token")
                raise Exception("Invalid token")
            
            userinfo = requests.get('https://discord.com/api/v9/users/@me', headers=self.headers).json()
            self.username = userinfo["username"]
            self.userid = userinfo["id"]
            print(f"[BOT {self.instance_id}] ✅ Logged in as {self.username} ({self.userid})")
        except Exception as e:
            print(f"[BOT {self.instance_id}] ❌ Token validation failed: {e}")
            raise
    
    def send_voice_state_update(self, channel_id, self_mute=False, self_deaf=False):
        """Send voice state update to join/leave/mute/unmute"""
        if not self.ws:
            return False
        
        try:
            vc_payload = {
                "op": 4,
                "d": {
                    "guild_id": self.guild_id,
                    "channel_id": channel_id,
                    "self_mute": self_mute,
                    "self_deaf": self_deaf
                }
            }
            self.ws.send(json.dumps(vc_payload))
            if channel_id:
                self.current_voice_channel = channel_id
                print(f"[BOT {self.instance_id}] Voice update - Channel: {channel_id}, Mute: {self_mute}, Deaf: {self_deaf}")
            else:
                self.current_voice_channel = None
                print(f"[BOT {self.instance_id}] Disconnected from voice")
            return True
        except Exception as e:
            print(f"[BOT {self.instance_id}] ❌ Voice state update failed: {e}")
            return False
    
    def heartbeat_sender(self):
        """Send heartbeat at regular intervals"""
        while self.ws and self.heartbeat_interval and self.running:
            time.sleep(self.heartbeat_interval / 1000)
            if self.ws and self.running:
                try:
                    self.ws.send(json.dumps({"op": 1, "d": self.last_sequence}))
                    print(f"[BOT {self.instance_id}] ❤️ Heartbeat sent")
                except:
                    break
    
    def run(self):
        """Main bot loop"""
        self.running = True
        
        try:
            self.ws = create_connection('wss://gateway.discord.gg/?v=9&encoding=json')
            
            hello = json.loads(self.ws.recv())
            self.heartbeat_interval = hello['d']['heartbeat_interval']
            
            auth = {
                "op": 2,
                "d": {
                    "token": self.token,
                    "properties": {
                        "$os": "Windows 10",
                        "$browser": "Google Chrome",
                        "$device": "Windows"
                    },
                    "presence": {"status": self.status, "afk": False}
                }
            }
            self.ws.send(json.dumps(auth))
            
            heartbeat_thread = threading.Thread(target=self.heartbeat_sender, daemon=True)
            heartbeat_thread.start()
            
            ready_received = False
            while not ready_received:
                event = json.loads(self.ws.recv())
                if event.get('t') == 'READY':
                    ready_received = True
                    print(f"[BOT {self.instance_id}] ✅ Connected to Discord Gateway")
            
            self.send_voice_state_update(self.channel_id, self.self_mute, self.self_deaf)
            print(f"[BOT {self.instance_id}] 🎤 Joined voice channel {self.channel_id}")
            
            while self.running:
                try:
                    event = json.loads(self.ws.recv())
                    
                    if event.get('s'):
                        self.last_sequence = event['s']
                    
                    if event.get('op') == 11:
                        pass
                    elif event.get('op') == 10:
                        self.heartbeat_interval = event['d']['heartbeat_interval']
                    elif event.get('t') == 'MESSAGE_CREATE':
                        self.message_handler(event, self)
                        
                except Exception as e:
                    print(f"[BOT {self.instance_id}] ❌ Event loop error: {e}")
                    break
                    
        except Exception as e:
            print(f"[BOT {self.instance_id}] ❌ Connection error: {e}")
        finally:
            self.running = False
            if self.ws:
                self.ws.close()
                self.ws = None

class MultiBotManager:
    """Manages multiple Discord bot instances"""
    
    def __init__(self, tokens, guild_id, channel_id, self_mute, self_deaf, status, message_handler):
        self.tokens = tokens
        self.guild_id = guild_id
        self.channel_id = channel_id
        self.self_mute = self_mute
        self.self_deaf = self_deaf
        self.status = status
        self.message_handler = message_handler
        
        self.bots = []
        self.bot_threads = []
        
        for idx, token in enumerate(tokens, 1):
            bot = BotInstance(
                token=token.strip(),
                instance_id=idx,
                guild_id=guild_id,
                channel_id=channel_id,
                self_mute=self_mute,
                self_deaf=self_deaf,
                status=status,
                message_handler=message_handler
            )
            self.bots.append(bot)
    
    def start_all(self):
        """Start all bot instances in separate threads"""
        print(f"\n{'='*60}")
        print(f"🚀 Starting {len(self.bots)} Discord Bot Instances...")
        print(f"{'='*60}\n")
        
        for bot in self.bots:
            thread = threading.Thread(target=self._run_bot_with_reconnect, args=(bot,), daemon=True)
            thread.start()
            self.bot_threads.append(thread)
            time.sleep(2)
        
        print(f"\n{'='*60}")
        print(f"✅ All {len(self.bots)} bots started successfully!")
        print(f"{'='*60}\n")
    
    def _run_bot_with_reconnect(self, bot):
        """Run a bot with automatic reconnection"""
        while True:
            try:
                bot.run()
                print(f"[BOT {bot.instance_id}] 🔄 Reconnecting in 5 seconds...")
                time.sleep(5)
            except KeyboardInterrupt:
                print(f"[BOT {bot.instance_id}] 👋 Shutting down...")
                break
            except Exception as e:
                print(f"[BOT {bot.instance_id}] ❌ Unexpected error: {e}")
                time.sleep(5)
    
    def get_bot_by_userid(self, userid):
        """Get bot instance by user ID"""
        for bot in self.bots:
            if bot.userid == userid:
                return bot
        return None
    
    def get_all_userids(self):
        """Get all bot user IDs"""
        return [bot.userid for bot in self.bots]
