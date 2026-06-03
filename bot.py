import discord
from discord.ext import commands
import asyncio
import re
from datetime import timedelta

# ===================== إعدادات البوت =====================
TOKEN = "TOKEN_هنا"  # ← حط التوكن بتاعك هنا
MUTE_DURATION_HOURS = 2  # مدة الميوت بالساعات

# ===================== قايمة السباب =====================
BAD_WORDS = [
    # عربي
    "كس", "طيز", "زب", "شرموط", "عرص", "متناك", "كسمك", "أبن المتناكة",
    "ابن الشرموطة", "يلعن", "كسأمك", "نيك", "بتتناك", "هبل", "أحا",
    "اتنيك", "منيوك", "قحبة", "وسخ", "تبان",
    # إنجليزي
    "fuck", "shit", "bitch", "ass", "asshole", "bastard", "cunt",
    "dick", "pussy", "whore", "slut", "motherfucker", "nigga", "nigger",
    "faggot", "retard", "idiot", "stupid", "dumbass", "prick"
]

# ===================== إعداد البوت =====================
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

def contains_bad_word(text: str) -> str | None:
    """بيشوف لو الرسالة فيها سب ويرجع الكلمة"""
    text_lower = text.lower()
    # شيل المسافات والرموز عشان يتعدى على التحايل
    text_clean = re.sub(r'[\s\.\-\_\*]', '', text_lower)
    
    for word in BAD_WORDS:
        word_clean = word.lower().replace(" ", "")
        if word_clean in text_clean:
            return word
    return None

@bot.event
async def on_ready():
    print(f"✅ البوت شغال: {bot.user}")

@bot.event
async def on_message(message: discord.Message):
    # تجاهل رسايل البوت نفسه
    if message.author.bot:
        return

    bad_word = contains_bad_word(message.content)
    
    if bad_word:
        member = message.author
        guild = message.guild

        # امسح الرسالة
        try:
            await message.delete()
        except discord.Forbidden:
            pass

        # ابعت رسالة تحذير
        warning_embed = discord.Embed(
            title="⚠️ تحذير | Warning",
            description=(
                f"**{member.mention}** استخدم كلام مش لايق!\n"
                f"**{member.mention}** used inappropriate language!\n\n"
                f"🔇 هيتعمله **Mute لمدة {MUTE_DURATION_HOURS} ساعات**\n"
                f"🔇 You will be **muted for {MUTE_DURATION_HOURS} hours**"
            ),
            color=discord.Color.red()
        )
        warning_embed.set_footer(text="⚠️ الكلام الوسخ ممنوع في السيرفر ده")

        try:
            warning_msg = await message.channel.send(embed=warning_embed)
        except discord.Forbidden:
            pass

        # عمل Timeout (Mute) لمدة ساعتين
        try:
            until = discord.utils.utcnow() + timedelta(hours=MUTE_DURATION_HOURS)
            await member.timeout(until, reason=f"سب: {bad_word}")
            print(f"🔇 تم ميوت {member} بسبب: {bad_word}")
        except discord.Forbidden:
            await message.channel.send(
                f"❌ مش قادر أعمل Mute لـ {member.mention} — تأكد إن البوت عنده صلاحية Moderate Members"
            )
        except Exception as e:
            print(f"خطأ: {e}")

        # امسح رسالة التحذير بعد 10 ثواني
        await asyncio.sleep(10)
        try:
            await warning_msg.delete()
        except:
            pass

    await bot.process_commands(message)

# ===================== كوماند يشيل الميوت يدوي =====================
@bot.command(name="unmute")
@commands.has_permissions(moderate_members=True)
async def unmute(ctx, member: discord.Member):
    """يشيل الميوت من عضو يدوياً - !unmute @عضو"""
    await member.timeout(None, reason="تم رفع الميوت يدوياً")
    await ctx.send(f"✅ تم رفع الميوت عن {member.mention}")

bot.run(TOKEN)
