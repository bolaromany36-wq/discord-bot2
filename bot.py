import discord
from discord.ext import commands
from discord import app_commands
import datetime
import os
from flask import Flask
from threading import Thread

# إعداد keep_alive للتشغيل المستمر
app = Flask('')

@app.route('/')
def home():
    return "Bot is alive!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# إعدادات البوت (بدون ملفات خارجية)
welcome_channel_id = None
monitor_channel_id = None
owner_id = None

# قائمة الكلمات السيئة (مدمجة، يمكن تعديلها هنا)
bad_words = [
    "كلمة سيئة 1",  # أضف كلماتك هنا
    "كلمة سيئة 2",
    "badword",
    # أضف المزيد
]

# إعداد البوت
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree

@bot.event
async def on_ready():
    print(f"✅ Bot is online as {bot.user}")
    try:
        await tree.sync()
        print("✅ Slash commands synced successfully.")
    except Exception as e:
        print(f"❌ Error syncing commands: {e}")

@bot.event
async def on_member_join(member):
    try:
        if welcome_channel_id:
            channel = bot.get_channel(welcome_channel_id)
            if channel:
                embed = discord.Embed(title="🎉 عضو جديد!", description=f"أهلاً {member.mention} في سيرفر **{member.guild.name}**", color=0x00ff00)
                embed.set_thumbnail(url=member.display_avatar.url)
                await channel.send(embed=embed)
    except Exception as e:
        print(f"❌ Error in on_member_join: {e}")

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    msg_content = message.content.lower()
    
    # التحقق من الكلمات السيئة
    for word in bad_words:
        if word in msg_content:
            try:
                if owner_id:
                    owner = await bot.fetch_user(owner_id)
                    embed = discord.Embed(title="🚨 تنبيه كلمات غير مناسبة", color=0xff0000)
                    embed.add_field(name="العضو", value=message.author.mention)
                    embed.add_field(name="الروم", value=message.channel.mention)
                    embed.add_field(name="الوقت", value=str(datetime.datetime.now()))
                    embed.add_field(name="الرسالة", value=message.content)
                    await owner.send(embed=embed)
            except Exception as e:
                print(f"❌ Error sending bad word alert: {e}")
            break

    # الأوامر النصية مع فحص الصلاحيات
    if message.content == "قفل":
        if message.author.guild_permissions.manage_channels:
            try:
                await message.channel.set_permissions(message.guild.default_role, send_messages=False)
                await message.channel.send("✅ تم قفل الشات في هذا الروم")
            except Exception as e:
                await message.channel.send(f"❌ خطأ في قفل الشات: {e}")
        else:
            await message.channel.send("❌ ليس لديك صلاحية لقفل الشات.")
    elif message.content == "فتح":
        if message.author.guild_permissions.manage_channels:
            try:
                await message.channel.set_permissions(message.guild.default_role, send_messages=True)
                await message.channel.send("✅ تم فتح الشات في هذا الروم")
            except Exception as e:
                await message.channel.send(f"❌ خطأ في فتح الشات: {e}")
        else:
            await message.channel.send("❌ ليس لديك صلاحية لفتح الشات.")
    elif message.content == "حذف الشات":
        if message.author.guild_permissions.manage_messages:
            try:
                await message.channel.purge(limit=100)
                await message.channel.send("🧹 تم حذف آخر 100 رسالة في هذا الروم", delete_after=3)
            except Exception as e:
                await message.channel.send(f"❌ خطأ في حذف الرسائل: {e}")
        else:
            await message.channel.send("❌ ليس لديك صلاحية لحذف الرسائل.")

    await bot.process_commands(message)

@tree.command(name="set-welcome-room", description="حدد روم الترحيب")
@app_commands.describe(channel="اختار الروم")
async def set_welcome_room(interaction: discord.Interaction, channel: discord.TextChannel):
    global welcome_channel_id
    welcome_channel_id = channel.id
    await interaction.response.send_message(f"✅ تم تحديد روم الترحيب: {channel.mention}", ephemeral=True)

@tree.command(name="set-owner", description="حدد صاحب البوت لتوصيل التنبيهات")
@app_commands.describe(user="اختار نفسك أو شخص آخر")
async def set_owner(interaction: discord.Interaction, user: discord.User):
    global owner_id
    owner_id = user.id
    await interaction.response.send_message(f"✅ تم تحديد صاحب البوت: {user.mention}", ephemeral=True)

@tree.command(name="monitor-room", description="حدد روم المراقبة")
@app_commands.describe(channel="اختار الروم")
async def set_monitor_room(interaction: discord.Interaction, channel: discord.TextChannel):
    global monitor_channel_id
    monitor_channel_id = channel.id
    await interaction.response.send_message(f"✅ تم تحديد روم المراقبة: {channel.mention}", ephemeral=True)

# تشغيل البوت مع التوكن (غير آمن، لا تشاركه)
keep_alive()
bot.run("MTQzNTM5NjI2NTczNDA0OTgxMg.GDd3lb.js-D_MP2N2vI7UbHLBHHkgnY62vcjcKbRxqJAc")
