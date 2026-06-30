import discord
from discord.ext import commands, tasks
import requests
import asyncio
import json
import os

DISCORD_BOT_TOKEN = ''

REFRESH_TOKEN_FILE = './tokens/refresh_token.json'
CLIENT_ID = ''
CLIENT_SECRET = ''
BROADCASTER_USER_ID = ''

TOKEN_URL = 'https://id.kick.com/oauth/token'
CHECK_URL = 'https://api.kick.com/public/v1/channels'

STREAM_TITLE = None
URL = None
SLUG = None


intents = discord.Intents.default()
bot = commands.Bot(command_prefix='!', intents=intents)

access_token = None
refresh_task = None
notified_live = False  

def load_refresh_token():
    if os.path.exists(REFRESH_TOKEN_FILE):
        with open(REFRESH_TOKEN_FILE, 'r') as f:
            data = json.load(f)
            return data["refresh_token"]

def save_refresh_token(token):
    with open(REFRESH_TOKEN_FILE, 'w') as f:
        json.dump({'refresh_token': token}, f)

async def refresh_access_token():
    global access_token, refresh_task
    refresh_token = load_refresh_token()
    print(refresh_token)
    data = {
        'grant_type': 'refresh_token',
        'refresh_token': refresh_token,
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
    }
    response = requests.post(TOKEN_URL, data=data)
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data['access_token']
        new_refresh_token = token_data.get('refresh_token', refresh_token)
        save_refresh_token(new_refresh_token)
        expires_in = token_data.get('expires_in', 3600)
        print('アクセストークン更新成功。次回更新まで', expires_in, '秒')

        if refresh_task:
            refresh_task.cancel()
        refresh_task = asyncio.create_task(schedule_refresh(expires_in - 60))  

    else:
        print('トークン更新エラー:', response.text)

async def schedule_refresh(delay):
    await asyncio.sleep(delay)
    await refresh_access_token()

async def check_live_status():
    global STREAM_TITLE,URL,CHANNEL_DESCRIPTION,SLUG
    headers = {'Authorization': f'Bearer {access_token}'}
    params = {'broadcaster_user_id': BROADCASTER_USER_ID}
    response = requests.get(CHECK_URL, headers=headers, params=params)
    if response.status_code == 200:
        data = response.json()

        is_live = data["data"][0]["stream"]["is_live"]
        STREAM_TITLE = data["data"][0]["stream_title"]
        URL = data["data"][0]["stream"]["url"]
        SLUG = data["data"][0]["slug"]


        return is_live
    else:
        print('配信情報取得エラー:', response.text)
        return False

@bot.event
async def on_ready():
    print(f'ログイン成功: {bot.user}')
    await refresh_access_token()
    check_status.start()


@tasks.loop(minutes=5)
async def check_status():
    global notified_live
    is_live = await check_live_status()
    status_channel = bot.get_channel(1350914615860527245)  

    if is_live and not notified_live:
        message = (
            f'{SLUG}が配信を開始しました\n'
            f'配信タイトル「{STREAM_TITLE}」\n'
            f'https://kick.com/{SLUG}'
        )
        await status_channel.send(message)
        notified_live = True

    elif not is_live and notified_live:
        print('配信がオフラインだから通知フラグオフ')
        notified_live = False
    else:
        print('配信状況に変化なし')

bot.run(DISCORD_BOT_TOKEN)
