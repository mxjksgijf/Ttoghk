import os, re, json, time, aiohttp, random
from rubpy import Client, filters
from rubpy.types import Updates
from datetime import datetime, timedelta
import jdatetime
from polls import POLL
#import soundfile as sf
#import numpy as np
from googletrans import Translator
import asyncio

spam_data = {}
SPAM_LIMIT = 5
SPAM_TIMEFRAME = 10

bot = Client("ai_bot",timeout=10000)
DATA_FILE = "data.json"
translator = Translator()

language_list = {
    "af": "Afrikaans 🇿🇦",
    "sq": "Albanian 🇦🇱",
    "ar": "Arabic 🇸🇦",
    "hy": "Armenian 🇦🇲",
    "bn": "Bengali 🇧🇩",
    "bs": "Bosnian 🇧🇦",
    "bg": "Bulgarian 🇧🇬",
    "ca": "Catalan 🇪🇸",
    "hr": "Croatian 🇭🇷",
    "cs": "Czech 🇨🇿",
    "da": "Danish 🇩🇰",
    "nl": "Dutch 🇳🇱",
    "en": "English 🇺🇸",
    "eo": "Esperanto 🌍",
    "et": "Estonian 🇪🇪",
    "tl": "Filipino 🇵🇭",
    "fi": "Finnish 🇫🇮",
    "fr": "French 🇫🇷",
    "de": "German 🇩🇪",
    "hi": "Hindi 🇮🇳",
    "hu": "Hungarian 🇭🇺",
    "it": "Italian 🇮🇹",
    "ja": "Japanese 🇯🇵",
    "jw": "Javanese 🇮🇩",
    "ko": "Korean 🇰🇷",
    "la": "Latin 🇮🇹",
    "ms": "Malay 🇲🇾",
    "no": "Norwegian 🇳🇴",
    "pl": "Polish 🇵🇱",
    "pt": "Portuguese 🇧🇷",
    "ro": "Romanian 🇷🇴",
    "ru": "Russian 🇷🇺",
    "sr": "Serbian 🇷🇸",
    "si": "Sinhalese 🇱🇰",
    "es": "Spanish 🇪🇸",
    "sv": "Swedish 🇸🇪",
    "ta": "Tamil 🇮🇳",
    "tr": "Turkish 🇹🇷",
    "uk": "Ukrainian 🇺🇦",
    "zh": "Chinese 🇨🇳",
    "fa": "Persian 🇮🇷"
}

ZODIAC_SIGNS = {
    "حمل": "♈",
    "ثور": "♉",
    "جوزا": "♊",
    "سرطان": "♋",
    "اسد": "♌",
    "سنبله": "♍",
    "میزان": "♎",
    "عقرب": "♏",
    "قوس": "♐",
    "جدی": "♑",
    "دلو": "♒",
    "حوت": "♓"
}

MONTH_EMOJIS = {
    "فروردین": "🌸",
    "اردیبهشت": "🌷",
    "خرداد": "☀️",
    "تیر": "🌞",
    "مرداد": "🔥",
    "شهریور": "🍂",
    "مهر": "🍁",
    "آبان": "🌧️",
    "آذر": "❄️",
    "دی": "🧊",
    "بهمن": "🌨️",
    "اسفند": "💐"
}

ANIMAL_EMOJIS = {
    "مورچه": "🐜",
    "خرس": "🐻",
    "زنبور": "🐝",
    "پرنده": "🐦",
    "گاومیش": "🐃",
    "گاو": "🐄",
    "گربه": "🐈",
    "چیتا": "🐆",
    "مرغ": "🐔",
    "خرچنگ": "🦀",
    "گوزن": "🦌",
    "دلفین": "🐬",
    "خرس قطبی": "🐻‍❄️",
    "اژدها": "🐉",
    "اردک": "🦆",
    "عقاب": "🦅",
    "فیل": "🐘",
    "ماهی": "🐟",
    "روباه": "🦊",
    "قورباغه": "🐸",
    "زرافه": "🦒",
    "بز": "🐐",
    "غاز": "🦢",
    "گوریل": "🦍",
    "همستر": "🐹",
    "اسب": "🐎",
    "شتر": "🐪",
    "شیر": "🦁",
    "لاک‌پشت": "🐢",
    "خرگوش": "🐇",
    "راسو": "🦡",
    "پاندا": "🐼",
    "طاووس": "🦚",
    "گراز": "🐗",
    "مار": "🐍",
    "عروس دریایی": "🪼",
    "سنجاب": "🐿️",
    "اختاپوس": "🐙",
    "پنگوئن": "🐧",
    "طوطی": "🦜",
    "خارپشت": "🦔",
    "جوجه‌تیغی": "🦔",
    "میمون": "🐒",
    "خوک": "🐖",
    "کوسه": "🦈",
    "عنکبوت": "🕷️",
    "ببر": "🐅",
    "لاک‌پشت دریایی": "🐢",
    "گرگ": "🐺",
    "کرگدن": "🦏",
    "گوسفند": "🐑",
    "روباه قطبی": "🦊",
    "سمور دریایی": "🦦",
    "وال": "🐋",
    "خروس": "🐓",
    "کایمان": "🐊",
    "عقرب": "🦂",
    "لک‌لک": "🦩",
    "شترمرغ": "🦃",
    "سگ": "🐕",
    "موش": "🐭",
}

def load_data():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            f.write("{}")
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, ValueError):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            f.write("{}")
        return {}

def get_learning_data(group_guid):
    group_data = get_group_data(group_guid)
    if "learning" not in group_data:
        group_data["learning"] = {"enabled": False, "phrases": {}}
    return group_data["learning"]

def save_learning_data(group_guid, learning_data):
    group_data = get_group_data(group_guid)
    group_data["learning"] = learning_data
    save_data(data)

def convert_sets_to_lists(data):
    if isinstance(data, set):
        return list(data)
    if isinstance(data, dict):
        return {key: convert_sets_to_lists(value) for key, value in data.items()}
    if isinstance(data, list):
        return [convert_sets_to_lists(item) for item in data]
    return data

def save_data(data):
    data = convert_sets_to_lists(data)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

data = load_data()

def get_group_data(group_guid):
    if group_guid not in data:
        data[group_guid] = {
            "volume": 100,
            "moaf": list(),
            "mute": list(),
            "kill": list(),
            "owners": list(),
            "special_users": list(),
            "warnings": {},
            "filter": list(),
            "stats_start_time": "",
            "daily_stats": {
                "total_messages": 0,
                "total_gifs": 0,
                "total_videos": 0,
                "total_photos": 0,
                "user_activity": {}
            },
            "warn_limit": 5,
            "timer_delete": 5,
            "filters_status": {
                "word_filter": False,
                "link_filter": False,
                "warning_filter": False,
                "forward_filter": False,
                "kill_system": False,
                "gif_filter": False,
                "photo_filter": False,
                "voice_filter": False,
                "music_filter": False,
                "video_filter": False,
                "hashtag_filter": False,
                "farewell": False,
                "wellcome": False,
                "learning": False,
                "speak": False
            }
        }
    return data[group_guid]

async def is_admin(user_guid, group_guid, update):
    try:
        group_data = get_group_data(group_guid)
        admin_members = await bot.get_group_admin_members(group_guid=group_guid)
        admin_guids = [admin.member_guid for admin in admin_members.in_chat_members] if admin_members else []
        if user_guid == data.get("admin_guid"):
            return True, "admin_user"
        if user_guid in admin_guids:
            return True, "admin_group"
        if user_guid in group_data.get("owners", []):
            return True, "owner_user"
        if user_guid in group_data.get("special_users", []):
            return True, "special_user"
        return False, "member_user"
    except Exception as e:
        return False, "error"

def get_user_display_name(info):
    if info.user.first_name:
        return info.user.first_name
    elif info.user.last_name:
        return info.user.last_name
    elif info.user.username:
        return info.user.username
    return "کاربر ناشناس"

async def extract_guid(update, command, timer_delete):
    guids = []
    if update.reply_message_id:
        msg = await bot.get_messages_by_id(object_guid=update.object_guid, message_ids=[update.reply_message_id])
        guids.append(msg.messages[0].author_object_guid)
    elif command in update.text:
        users = update.text.split(command)[1].split()
        for user in users:
            guid = user.strip("@")
            guid = await bot.get_info(username=guid)
            guids.append(guid.user.user_guid)
    else:
        await update.reply("❗️- لطفا ریپلای کنید یا شناسه وارد کنید!", auto_delete=timer_delete)
        return None
    return guids

def word_to_hyperlink_format(word):
    return "/".join(list(word))

def format_filter_for_display(filter_text):
    words = filter_text.split()
    formatted_words = [word_to_hyperlink_format(word) for word in words]
    return " ".join(formatted_words)

#top_users
def increment_user_messages(group_guid, user_guid):
    if "activity" not in data[group_guid]:
        data[group_guid]["activity"] = {}
    if user_guid not in data[group_guid]["activity"]:
        data[group_guid]["activity"][user_guid] = 0
    data[group_guid]["activity"][user_guid] += 1
    save_data(data)

#delete_code
@bot.on_message_updates(filters.is_group)
async def anti_code_hanging(update: Updates):
	try:
		if re.search(r"(\d+\.\d+(\.\d+)*|\d{3,}\.\d+)", update.text.lower()):
			await update.delete()
	except Exception as e:
		pass

#اطلاعات دارو
@bot.on_message_updates(filters.commands("دارو", prefixes=""), filters.is_group)
async def get_drug_info(update: Updates):
    try:
        command_parts = update.text.split()
        if len(command_parts) < 2:
            await update.reply("❌ لطفاً نام دارو را وارد کنید. مثال: دارو ترامادول", auto_delete=30)
            return
        drug_name = " ".join(command_parts[1:])
        async with aiohttp.ClientSession() as session:
            url = f"https://api-free.ir/api2/daro/?text={drug_name}"
            async with session.get(url) as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=30)
                    return            
                data = await response.json()
                if not data["ok"]:
                    await update.reply("❌ نتایج مناسبی برای دارو پیدا نشد.", auto_delete=30)
                    return                
                result = data['result']
                usage = result.split('عوارض جانبي:')[0].strip()
                side_effects = result.split('عوارض جانبي:')[1].split('تداخل دارويي:')[0].strip()
                drug_interactions = result.split('تداخل دارويي:')[1].split('مکانيسم اثر:')[0].strip()
                mechanism_of_action = result.split('مکانيسم اثر:')[1].split('فارماكوكينتيك:')[0].strip()
                pharmacokinetics = result.split('فارماكوكينتيک:')[1].split('اشكال دارويي:')[0].strip()
                dosage_forms = result.split('اشكال دارويي:')[1].split('اطلاعات دیگر:')[0].strip()
                other_info = result.split('اطلاعات دیگر:')[1].strip()
                response_text = (
                    f"〔 💊 اطلاعات دارو 〕\n\n"
                    f"〔 📛 دارو 〕→ {drug_name}\n\n"
                    f"〔 📝 موارد مصرف 〕→\n{usage}\n\n"
                    f"〔 ⚠️ عوارض جانبی 〕→\n{side_effects}\n\n"
                    f"〔 💉 مکانيسم اثر 〕→\n{mechanism_of_action}\n\n"
                    f"〔 ⚖️ تداخل دارويي 〕→\n{drug_interactions}\n\n"
                    f"〔 🔍 فارماکولوژی 〕→\n{pharmacokinetics}\n\n"
                    f"〔 💊 اشکال دارویی 〕→\n{dosage_forms}\n\n"
                    f"〔 ℹ️ اطلاعات بیشتر 〕→\n{other_info}\n\n"
                )
                await update.reply(response_text, auto_delete=30)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=30)

#آب و هوا
@bot.on_message_updates(filters.commands("آب و هوا", prefixes=""), filters.is_group)
async def get_weather_info(update: Updates):
    try:
        command_parts = update.text.split()
        if len(command_parts) < 2:
            await update.reply("❌ لطفاً نام شهر را وارد کنید. مثال: آب و هوا کرمانشاه", auto_delete=30)
            return
        city_name = " ".join(command_parts[1:])
        async with aiohttp.ClientSession() as session:
            # استفاده از API جدید
            url = f"https://api-free.ir/api2/weather/?city={city_name}"
            async with session.get(url) as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=30)
                    return            
                data = await response.json()
                if not data["ok"]:
                    await update.reply("❌ نتایج مناسبی برای وضعیت آب و هوا پیدا نشد.", auto_delete=30)
                    return                
                city = data['result']['city']
                temperature = data['result']['temperature']
                feels_like = data['result']['feels_like']
                description = data['result']['description']
                min_temp = data['result']['temperature_min']
                max_temp = data['result']['temperature_max']
                humidity = data['result']['humidity']
                wind_speed = data['result']['wind_speed']
                wind_direction = data['result']['wind_direction']
                visibility = data['result']['visibility']
                sunrise = data['result']['sunrise']
                sunset = data['result']['sunset']
                
                response_text = (
                    f"〔 🌤 اطلاعات وضعیت هوا 〕\n\n"
                    f"〔 🌆 شهر 〕→ {city}\n"
                    f"〔 🌡 دمای فعلی 〕→ {temperature}°C\n"
                    f"〔 🌡 دمای احساس شده 〕→ {feels_like}°C\n"
                    f"〔 🌫 شرایط هوا 〕→ {description}\n"
                    f"〔 🌡 حداقل دما 〕→ {min_temp}°C\n"
                    f"〔 🌡 حداکثر دما 〕→ {max_temp}°C\n"
                    f"〔 💧 رطوبت 〕→ {humidity}%\n"
                    f"〔 🌬 سرعت باد 〕→ {wind_speed} m/s\n"
                    f"〔 🔄 جهت باد 〕→ {wind_direction}°\n"
                    f"〔 🌫 دید افقی 〕→ {visibility / 1000} km\n"
                    f"〔 🌅 زمان طلوع خورشید 〕→ {sunrise}\n"
                    f"〔 🌇 زمان غروب خورشید 〕→ {sunset}\n"
                )
                await update.reply(response_text, auto_delete=30)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=30)

#مترجم
@bot.on_message_updates(filters.commands("ترجمه", prefixes=""), filters.is_group)
async def translate_text(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        command_parts = update.text.split("ترجمه")[1].strip()
        if not command_parts:
            await update.reply("❌ لطفاً زبان مقصد را بعد از دستور وارد کنید.\n📜 مثال: `! ترجمه english`", auto_delete=timer_delete)
            return
        target_language_code = None
        for code, name in language_list.items():
            if command_parts.lower() in name.lower() or command_parts.lower() == code:
                target_language_code = code
                break
        if not target_language_code:
            available_languages = ", ".join([f"{name}" for name in language_list.values()])
            await update.reply(
                f"❌ زبان `{command_parts}` پیدا نشد.\n📜 زبان‌های معتبر:\n{available_languages}",
                auto_delete=timer_delete,
            )
            return
        if not update.reply_message_id:
            await update.reply("❌ لطفاً به یک پیام برای ترجمه ریپلای کنید.", auto_delete=timer_delete)
            return
        replied_message = await bot.get_messages_by_id(object_guid=update.object_guid, message_ids=[update.reply_message_id])
        original_text = replied_message.messages[0].text
        detected_language = translator.detect(original_text).lang
        if detected_language == "fa" and target_language_code != "en":
            intermediate_translation = translator.translate(original_text, dest="en").text
            final_translation = translator.translate(intermediate_translation, dest=target_language_code).text
        else:
            final_translation = translator.translate(original_text, dest=target_language_code).text
        response_text = (
            "〔 🌍 ترجمه شما 〕\n\n"
            f"〔 🔤 ترجمه به زبان `{language_list[target_language_code]}` 〕→ {final_translation}\n"
        )
        await update.reply(response_text, auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=timer_delete)

#لیست زبان ها
@bot.on_message_updates(filters.commands("لیست زبان ها", prefixes=""), filters.is_group)
async def send_language_list(update: Updates):
    try:
        language_list_str = "\n".join(
            [f"〔{name}〕→ 「{code}」" for code, name in language_list.items()]
        )
        response_text = (
            f"〔 📜 زبان‌ها 〕\n\n"
            f"{language_list_str}\n\n"
        )
        await update.reply(response_text, auto_delete=30)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=30)

#قیمت ارز
@bot.on_message_updates(filters.commands("قیمت ارز", prefixes=""), filters.is_group)
async def get_crypto_price(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        crypto_name = update.text.split("قیمت ارز")[1].strip().lower()
        if not crypto_name:
            await update.reply("❗ لطفاً نام ارز دیجیتال را پس از دستور وارد کنید.\nمثال: قیمت ارز دیجیتال btc", auto_delete=timer_delete)
            return
        async with aiohttp.ClientSession() as session:
            url = f"https://info-benyamin.liara.run/get_crypto_price?crypto_name={crypto_name}&amount=1"
            async with session.get(url) as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=timer_delete)
                    return
                data = await response.json()
                if not data.get("success"):
                    await update.reply("❌ اطلاعات ارز دیجیتال پیدا نشد.", auto_delete=timer_delete)
                    return
                price_toman = data["price_toman"]
                price_usd = data["price_usd"]
                trend = data["trend"]
                response_text = (
                    f"〔 💰 قیمت ارز دیجیتال 〕\n\n"
                    f"〔 📊 ارز 〕→ {crypto_name.upper()}\n"
                    f"〔 💵 قیمت به تومان 〕→ {price_toman} تومان\n"
                    f"〔 💲 قیمت به دلار 〕→ {price_usd} USD\n"
                    f"〔 📈 روند 〕→ {trend}\n\n"
                )
                await update.reply(response_text, auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=timer_delete)

#ویکی
@bot.on_message_updates(filters.commands("ویکی پدیا", prefixes=""), filters.is_group)
async def wikipedia_info(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        command_parts = update.text.split("ویکی پدیا")[1].strip()
        print(command_parts)
        if len(command_parts) < 2:
            await update.reply("❌ لطفاً عنوان موردنظر را بعد از دستور وارد کنید.", auto_delete=timer_delete)
            return
        query = command_parts
        async with aiohttp.ClientSession() as session:
            url = f"https://req.wiki-api.ir/apis-2/Wikipedia?q={query}"
            async with session.get(url) as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=timer_delete)
                    return
                data = await response.json()
                if not data.get("status"):
                    await update.reply("❌ اطلاعاتی برای این مورد یافت نشد.", auto_delete=timer_delete)
                    return
                results = data.get("results", {})
                image = results.get("image", None)
                title = results.get("title", "نامشخص")
                description = results.get("description", "بدون توضیحات")
                response_text = (
                    "〔 🌐 اطلاعات ویکی‌پدیا 〕\n\n"
                    f"〔 📌 عنوان 〕→ {title}\n"
                    f"〔 📖 توضیحات 〕→ {description}\n"
                )
                if image:
                    await update.reply_document(
                        document=image,
                        caption=response_text,
                        auto_delete=timer_delete,
                        file_name="viki.png"
                    )
                else:
                    await update.reply(response_text, auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=timer_delete)

#اینستا_دانلودر
@bot.on_message_updates(filters.commands("اینستا", prefixes=""), filters.is_group)
async def instagram_downloader(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        command_parts = update.text.split(maxsplit=1)
        if len(command_parts) < 2:
            await update.reply("❌ لطفاً لینک پست یا ریلز اینستاگرام را وارد کنید.", auto_delete=timer_delete)
            return
        link = command_parts[1].strip()
        if not link.startswith("https://www.instagram.com/"):
            await update.reply("❌ لینک وارد شده معتبر نیست. لطفاً یک لینک اینستاگرام صحیح وارد کنید.", auto_delete=timer_delete)
            return
        async with aiohttp.ClientSession() as session:
            url = f"https://req.wiki-api.ir/apis-2/InstagramDownloader?link={link}"
            async with session.get(url) as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=timer_delete)
                    return
                data = await response.json()
                if not data.get("status"):
                    await update.reply("❌ مشکلی در دریافت اطلاعات از سرور وجود دارد.", auto_delete=timer_delete)
                    return
                results = data.get("results", {})
                owner = results.get("owner", "نامشخص")
                caption = results.get("caption", "بدون توضیحات")
                comments = results.get("comments", "۰")
                views = results.get("views", "۰")
                shares = results.get("shares", "۰")
                medias = results.get("medias", [])
                if not medias:
                    await update.reply("❌ هیچ رسانه‌ای برای دانلود یافت نشد.", auto_delete=timer_delete)
                    return
                media = medias[0]
                media_type = media.get("type", "unknown")
                download_link = media.get("download_link", "")
                response_text = (
                    "〔 📥 دانلود از اینستاگرام 〕\n\n"
                    f"〔 👤 مالک 〕→ {owner}\n"
                    f"〔 📝 توضیحات 〕→ {caption}\n"
                    f"〔 💬 نظرات 〕→ {comments}\n"
                    f"〔 👁️ بازدیدها 〕→ {views}\n"
                    f"〔 🔄 اشتراک‌گذاری‌ها 〕→ {shares}\n"
                )
                if media_type == "video":
                    await update.reply_document(
                        document=download_link,
                        caption=response_text,
                        file_name="video.mp4",
                        auto_delete=timer_delete
                    )
                elif media_type == "image":
                    await update.reply_document(
                        document=download_link,
                        caption=response_text,
                        file_name="image.png",
                        auto_delete=timer_delete
                    )
                else:
                    await update.reply("❌ نوع رسانه پشتیبانی نمی‌شود.", auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=timer_delete)

#جمینی
@bot.on_message_updates(filters.commands("", prefixes="+"), filters.is_group)
async def handle_gemini_question(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        question = update.text[1:].strip()
        if not question:
            await update.reply("❗ لطفاً سوال خود را پس از '!!' وارد کنید.", auto_delete=timer_delete)
            return
        async with aiohttp.ClientSession() as session:
            url = f"https://req.wiki-api.ir/apis-1/GeminiPro?q={question}"
            async with session.get(url) as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=timer_delete)
                    return
                data = await response.json()
                if not data.get("status"):
                    await update.reply("❌ پاسخی از API دریافت نشد.", auto_delete=timer_delete)
                    return
                result = data.get("results", "پاسخی برای این سوال وجود ندارد.")
                response_text = (
                    "〔 🤖 پاسخ جمینی پرو 〕\n\n"
                    f"❓ سوال شما: {question}\n\n"
                    f"💡 پاسخ: {result}\n\n"
                    )              
                await update.reply(response_text, auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=timer_delete)

#اوقات_شرعی
@bot.on_message_updates(filters.commands("اوقات شرعی", prefixes=""), filters.is_group)
async def get_prayer_times(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        city = update.text.split("اوقات شرعی")[1].strip()
        if not city:
            await update.reply("❗ لطفاً نام شهر را پس از دستور وارد کنید.\nمثال: اوقات شرعی تهران", auto_delete=timer_delete)
            return
        async with aiohttp.ClientSession() as session:
            url = f"https://api.codebazan.ir/owghat/?city={city}"
            async with session.get(url) as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=timer_delete)
                    return
                data = await response.json()
                if not data.get("Ok") or not data.get("Result"):
                    await update.reply(f"❌ اطلاعاتی برای شهر '{city}' یافت نشد.", auto_delete=timer_delete)
                    return
                result = data["Result"][0]
                shahr = result.get("shahr", "نامشخص")
                tarikh = result.get("tarikh", "نامشخص")
                azansobh = result.get("azansobh", "نامشخص")
                toloat = result.get("toloaftab", "نامشخص")
                azanzohr = result.get("azanzohr", "نامشخص")
                ghorub = result.get("ghorubaftab", "نامشخص")
                maghreb = result.get("azanmaghreb", "نامشخص")
                nimeshab = result.get("nimeshab", "نامشخص")
                response_text = (
                    "〔 🕌 اوقات شرعی 〕\n\n"
                    f"〔 📍 شهر 〕→ {shahr}\n"
                    f"〔 📅 تاریخ 〕→ {tarikh}\n\n"
                    f"〔 🔔 اذان صبح 〕→ {azansobh}\n"
                    f"〔 🌅 طلوع آفتاب 〕→ {toloat}\n"
                    f"〔 🕛 اذان ظهر 〕→ {azanzohr}\n"
                    f"〔 🌇 غروب آفتاب 〕→ {ghorub}\n"
                    f"〔 🌃 اذان مغرب 〕→ {maghreb}\n"
                    f"〔 🕰 نیمه شب 〕→ {nimeshab}\n"
                )
                await update.reply(response_text, auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=timer_delete)

#ویس_مرد
@bot.on_message_updates(filters.commands("ویس مرد", prefixes=""), filters.is_group)
async def voice_male(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        text = update.text.split("ویس مرد")[1].strip()
        if not text:
            await update.reply("❗️ لطفا متنی برای تولید ویس وارد کنید.", auto_delete=timer_delete)
            return
        async with aiohttp.ClientSession() as session:
            async with session.get(f"https://api-free.ir/api/voice.php?text={text}&mod=FaridNeural") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=timer_delete)
                    return
                data = await response.json()
                if data.get("ok"):
                    voice_url = data.get("result")
                    await update.reply_voice(voice=voice_url, auto_delete=timer_delete)
                else:
                    await update.reply("❌ مشکلی در تولید ویس پیش آمد.", auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=timer_delete)

#ویس_زن
@bot.on_message_updates(filters.commands("ویس زن", prefixes=""), filters.is_group)
async def voice_female(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        text = update.text.split("ویس زن")[1].strip()
        if not text:
            await update.reply("❗️ لطفا متنی برای تولید ویس وارد کنید.", auto_delete=timer_delete)
            return
        async with aiohttp.ClientSession() as session:
            async with session.get(f"https://api-free.ir/api/voice.php?text={text}&mod=DilaraNeural") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=timer_delete)
                    return
                data = await response.json()
                if data.get("ok"):
                    voice_url = data.get("result")
                    await update.reply_voice(voice=voice_url, auto_delete=timer_delete)
                else:
                    await update.reply("❌ مشکلی در تولید ویس پیش آمد.", auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=timer_delete)

#چت_جیپیتی
@bot.on_message_updates(filters.commands("", prefixes="!"), filters.is_group)
async def get_question_answer(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        command_parts = update.text.split("!")
        if len(command_parts) < 2:
            await update.reply("❌ لطفاً سوال خود را بعد از علامت `!` وارد کنید.\n📜 مثال: `! سوال شما چیست؟`", auto_delete=timer_delete)
            return
        question = command_parts[1].strip()
        async with aiohttp.ClientSession() as session:
            url_gpt4 = f"https://api.api-code.ir/gpt-4/?text={question}"
            url_chat_gpt = f"https://api-free.ir/api/chat.php?text={question}"
            async def fetch_gpt4():
                try:
                    async with session.get(url_gpt4, timeout=20) as response:
                        if response.status == 200:
                            data = await response.json()
                            if data.get("status") == 200:
                                return data.get("Result", "پاسخ از GPT-4: یافت نشد.")
                        return "پاسخ از GPT-4: خطا در دریافت پاسخ"
                except Exception as e:
                    return f"خطا در دریافت از GPT-4: {e}"
            async def fetch_chat_gpt():
                try:
                    async with session.get(url_chat_gpt, timeout=20) as response:
                        if response.status == 200:
                            data = await response.json()
                            if data.get("ok"):
                                return data.get("result", "پاسخ از چت جی پی تی: یافت نشد.")
                        return "پاسخ از چت جی پی تی: خطا در دریافت پاسخ"
                except Exception as e:
                    return f"خطا در دریافت از چت جی پی تی: {e}"
            responses = await asyncio.gather(fetch_gpt4(), fetch_chat_gpt(), return_exceptions=True)
            for response in responses:
                if isinstance(response, str) and "خطا" not in response:
                    response_text = (
                        "〔 ❓ سوال شما 〕\n\n"
                        f"〔 📝 سوال 〕→ {question}\n\n"
                        f"〔 💬 پاسخ 〕→ {response}\n\n"
                    )
                    await update.reply(response_text, auto_delete=timer_delete)
                    return
            await update.reply("❌ مشکلی در دریافت پاسخ از وب‌سرویس‌ها پیش آمد.", auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=timer_delete)

#هواشناسی
@bot.on_message_updates(filters.commands("هواشناسی", prefixes=""), filters.is_group)
async def get_weather_info(update: Updates):
    try:
        command_parts = update.text.split()
        if len(command_parts) < 2:
            await update.reply("❌ لطفاً نام شهر را وارد کنید. مثال: هواشناسی کرمانشاه", auto_delete=30)
            return
        city_name = " ".join(command_parts[1:])
        translator = Translator()
        translated_city = translator.translate(city_name, src='fa', dest='en')
        async with aiohttp.ClientSession() as session:
            url = f"https://api.codebazan.ir/havairan/?unit=metric&city={translated_city.text}"
            async with session.get(url) as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=30)
                    return            
                data = await response.json()
                if "city" not in data:
                    await update.reply("❌ نتایج مناسبی برای وضعیت آب و هوا پیدا نشد.", auto_delete=30)
                    return            
                city = data['city']
                temperature = data['temperature']
                feels_like = data['feels_like']
                description = data['description']
                min_temp = data['temperature_min']
                max_temp = data['temperature_max']
                humidity = data['humidity']
                wind_speed = data['wind_speed']
                wind_direction = data['wind_direction']
                visibility = data['visibility']
                sunrise = data['sunrise']
                sunset = data['sunset']
                sunrise_time = datetime.strptime(sunrise, '%H:%M:%S').strftime('%I:%M %p')
                sunset_time = datetime.strptime(sunset, '%H:%M:%S').strftime('%I:%M %p')
                response_text = (
                    f"〔 🌤 اطلاعات وضعیت هوا 〕\n\n"
                    f"〔 🌆 شهر 〕→ {city}\n"
                    f"〔 🌡 دمای فعلی 〕→ {temperature}°C\n"
                    f"〔 🌡 دمای احساس شده 〕→ {feels_like}°C\n"
                    f"〔 🌫 شرایط هوا 〕→ {description}\n"
                    f"〔 🌡 حداقل دما 〕→ {min_temp}°C\n"
                    f"〔 🌡 حداکثر دما 〕→ {max_temp}°C\n"
                    f"〔 💧 رطوبت 〕→ {humidity}%\n"
                    f"〔 🌬 سرعت باد 〕→ {wind_speed} m/s\n"
                    f"〔 🔄 جهت باد 〕→ {wind_direction}°\n"
                    f"〔 🌫 دید افقی 〕→ {visibility / 1000} km\n"
                    f"〔 🌅 زمان طلوع خورشید 〕→ {sunrise_time}\n"
                    f"〔 🌇 زمان غروب خورشید 〕→ {sunset_time}\n"
                )
                await update.reply(response_text, auto_delete=30)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=30)

#بورس
@bot.on_message_updates(filters.commands("بورس", prefixes=""), filters.is_group)
async def get_stock_price(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.codebazan.ir/bours") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=timer_delete)
                    return
                try:
                    data = await response.json()
                except Exception:
                    await update.reply("❌ پاسخ سرور معتبر نیست.", auto_delete=timer_delete)
                    return
                if not data.get("Ok"):
                    await update.reply("❌ هیچ داده‌ای برای بورس دریافت نشد.", auto_delete=timer_delete)
                    return
                result = data.get("Result")[0]
                update_date = result["update"]
                current_price = result["nerkh-feli"]
                highest_price = result["balatarin-gheymat"]
                lowest_price = result["paintarin-gheymat"]
                previous_price = result["nerkh-diruz"]
                response_text = (
                    "〔 📈 اطلاعات بورس امروز 〕\n\n"
                    f"〔 📅 تاریخ به‌روزرسانی 〕→ {update_date}\n"
                    f"〔 💵 نرخ فعلی 〕→ {current_price} ریال\n"
                    f"〔 🔝 بالاترین قیمت 〕→ {highest_price} ریال\n"
                    f"〔 🔻 پایین‌ترین قیمت 〕→ {lowest_price} ریال\n"
                    f"〔 🏷 نرخ دیروز 〕→ {previous_price} ریال\n"
                )
                await update.reply(response_text, auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#طلا
@bot.on_message_updates(filters.commands("طلا", prefixes=""), filters.is_group)
async def get_gold_prices(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        async with aiohttp.ClientSession() as session:
            async with session.get("http://api.codebazan.ir/arz/?type=tala") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=timer_delete)
                    return
                try:
                    data = await response.json()
                except Exception:
                    await update.reply("❌ پاسخ سرور معتبر نیست.", auto_delete=timer_delete)
                    return
                if not data.get("Ok"):
                    await update.reply("❌ هیچ داده‌ای برای طلا دریافت نشد.", auto_delete=timer_delete)
                    return
                gold_emojis = {
                    "طلای ۱۸ عیار / 750": "🥇", "طلای ۱۸ عیار / 740": "💰",
                    "طلای ۲۴ عیار": "✨", "طلای دست دوم": "🔄", "مثقال طلا": "🪙",
                    "مثقال / بدون حباب": "💎", "حباب آبشده": "🌟", "مثقال / بر مبنای سکه": "💍",
                    "آبشده نقدی": "💵", "آبشده بنکداری": "🏦", "آبشده کمتر از کیلو": "⚖️",
                    "گرم نقره ۹۲۵": "🪙", "گرم نقره ۹۹۹": "🪙", "صندوق طلای عیار": "📦",
                    "صندوق طلای لوتوس": "🌷", "صندوق طلای زر": "🏅", "صندوق طلای گوهر": "💍",
                    "صندوق طلای گنج": "💎", "صندوق طلای نفیس": "💎", "صندوق طلای نهال": "🌱",
                    "صندوق طلای کهربا": "🍯", "صندوق طلای زرفام": "🛍", "صندوق طلای مثقال": "🔢",
                    "صندوق طلای آلتون": "⚜️", "صندوق طلای تابش": "☀️", "صندوق طلای جواهر": "💎",
                    "صندوق طلای ناب": "🍀"
                }
                gold_prices = []
                for item in data["Result"]:
                    name = item['name'].strip()
                    price = item['price'].replace(",", "٬")
                    emoji = gold_emojis.get(name, "💰")
                    gold_prices.append(f"〔 {emoji} {name} 〕→ {price} ریال")
                gold_text = "\n".join(gold_prices)
                response_text = (
                    "〔 💎 نرخ طلا امروز 〕\n\n"
                    f"{gold_text}\n"
                )
                await update.reply(response_text, auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#ارز
@bot.on_message_updates(filters.commands("ارز", prefixes=""), filters.is_group)
async def get_exchange_rates(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        async with aiohttp.ClientSession() as session:
            async with session.get("http://api.codebazan.ir/arz/?type=arz") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=timer_delete)
                    return                
                try:
                    data = await response.json()
                except Exception:
                    await update.reply("❌ پاسخ سرور معتبر نیست.", auto_delete=timer_delete)
                    return
                if not data.get("Result"):
                    await update.reply("❌ هیچ داده‌ای برای ارز دریافت نشد.", auto_delete=timer_delete)
                    return
                currency_emojis = {
                    "دلار": "💵", "یورو": "💶", "درهم امارات": "🇦🇪",
                    "پوند انگلیس": "💷", "لیر ترکیه": "🇹🇷", "فرانک سوئیس": "🇨🇭",
                    "یوان چین": "🇨🇳", "ین ژاپن (100 ین)": "🇯🇵", "وون کره جنوبی": "🇰🇷",
                    "دلار کانادا": "🇨🇦", "دلار استرالیا": "🇦🇺", "دلار نیوزیلند": "🇳🇿",
                    "دلار سنگاپور": "🇸🇬", "روپیه هند": "🇮🇳", "روپیه پاکستان": "🇵🇰",
                    "دینار عراق": "🇮🇶", "پوند سوریه": "🇸🇾", "افغانی": "🇦🇫",
                    "کرون دانمارک": "🇩🇰", "کرون سوئد": "🇸🇪", "کرون نروژ": "🇳🇴",
                    "ریال عربستان": "🇸🇦", "ریال قطر": "🇶🇦", "ریال عمان": "🇴🇲",
                    "دینار کویت": "🇰🇼", "دینار بحرین": "🇧🇭", "رینگیت مالزی": "🇲🇾",
                    "بات تایلند": "🇹🇭", "دلار هنگ کنگ": "🇭🇰", "روبل روسیه": "🇷🇺",
                    "منات آذربایجان": "🇦🇿", "درام ارمنستان": "🇦🇲", "لاری گرجستان": "🇬🇪",
                    "سوم قرقیزستان": "🇰🇬", "سامانی تاجیکستان": "🇹🇯", "منات ترکمنستان": "🇹🇲"
                }
                rates = []
                for item in data["Result"]:
                    name = item['name'].strip()
                    price = item['price'].replace(",", "٬")
                    emoji = currency_emojis.get(name, "💲")
                    rates.append(f"〔 {emoji} {name} 〕→ {price} ریال")
                rates_text = "\n".join(rates)
                response_text = (
                    "〔 💹 نرخ ارز امروز 〕\n\n"
                    f"{rates_text}\n"
                )
                await update.reply(response_text, auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#عدد
@bot.on_message_updates(filters.commands("عدد", prefixes=""), filters.is_group)
async def number_to_words(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        text = update.text.split("عدد", 1)[1].strip()
        if not text.isdigit():
            await update.reply("❌ لطفاً یک عدد صحیح وارد کنید. مثال: عدد 100", auto_delete=timer_delete)
            return
        async with aiohttp.ClientSession() as session:
            async with session.get(f"https://api.codebazan.ir/adad/?text={text}") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.", auto_delete=timer_delete)
                    return
                data = await response.json()
                if not data.get("ok") or "result" not in data:
                    await update.reply("❌ مشکلی در دریافت اطلاعات وجود دارد.", auto_delete=timer_delete)
                    return
                result = data["result"]
                number_fa = result.get("fa", "نامشخص")
                number_fatext = result.get("fatext", "نامشخص")
                number_en = result.get("en", "نامشخص")
                response_text = (
                    "〔 🔢 تبدیل عدد به حروف 〕\n\n"
                    f"〔 🔸 عدد وارد شده 〕→ {text}\n"
                    f"〔 🔹 عدد در ارقام فارسی 〕→ {number_fa}\n"
                    f"〔 📝 عدد به حروف فارسی 〕→ {number_fatext}\n"
                    f"〔 🔺 عدد در ارقام لاتین 〕→ {number_en}\n"
                )
                await update.reply(response_text, auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}", auto_delete=timer_delete)

# نظرسنجی
@bot.on_message_updates(filters.commands("نظرسنجی", prefixes=""), filters.is_group)
async def send_poll(update: Updates):
    random_question = random.choice(POLL)
    question = random_question["question"]
    options = random_question["options"]
    correct_option_index = options.index(random_question["correct_answer"])
    try:
        await bot.create_poll(
            object_guid=update.object_guid,
            question=question,
            options=options,
            type='Quiz',
            is_anonymous=True,
            allows_multiple_answers=False,            correct_option_index=correct_option_index,
            explanation="پاسخ صحیح برای این سوال!",
            reply_to_message_id=update.message_id
        )
    except Exception as e:
        await update.reply(f"⚠️ خطا در ارسال نظرسنجی: {str(e)}", auto_delete=10)

#چالش
@bot.on_message_updates(filters.commands("چالش", ""), filters.is_group)
async def challenge_command(update: Updates):
    try:
        file_path = "challenge.txt"
        with open(file_path, "r", encoding="utf-8") as file:
            challenges = file.read().split("\n")
        challenges = [challenge for challenge in challenges if challenge.strip()]
        if challenges:
            selected_challenge = random.choice(challenges)
            await update.reply(f"〔 🎯 چالش 〕\n\n{selected_challenge}")
        else:
            await update.reply("❌ فایل خالی است یا چالشی برای نمایش وجود ندارد.")

    except FileNotFoundError:
        await update.reply("❌ فایل challenge.txt پیدا نشد. لطفاً از وجود فایل اطمینان حاصل کنید.")
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")
	
#تولد
@bot.on_message_updates(filters.commands("اطلاعات تولد", prefixes=""), filters.is_group)
async def get_birth_info(update: Updates):
    try:
        command_parts = update.text.split()
        if len(command_parts) != 5:
            await update.reply("❌ لطفاً اطلاعات تولد را به‌درستی وارد کنید.\nمثال: اطلاعات تولد 31 2 1385")
            return
        day, month, year = command_parts[2], command_parts[3], command_parts[4]
        if not (day.isdigit() and month.isdigit() and year.isdigit()):
            await update.reply("❌ لطفاً اعداد معتبر وارد کنید.")
            return
        async with aiohttp.ClientSession() as session:
            async with session.get(f"https://api.codebazan.ir/birth/index.php?year={year}&month={month}&day={day}") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return
                data = await response.json()
                if not data.get("ok") or not data.get("results"):
                    await update.reply("❌ مشکلی در دریافت اطلاعات تولد وجود دارد.")
                    return
                results = data["results"]
                tavalod = results["Tavalod"]
                miladi = results["Miladi"]
                ghamari = results["Ghamari"]
                sal = results["Sal"]
                mah = results["Mah"]
                roz = results["Roz"]
                roze = results["Roze"]
                roz_hafte = results["RozHafte"]
                fasl_sal = results["FaslSAL"]
                heyvan_sal = results["HeyvanSal"]
                namad_mah = results["NamadMah"]
                mande_tavalod = results["MandeTavalod"]
                charkhesh_mah = results["CharkheshMah"]
                sang_mah = results["SangMah"]
                response_text = (
                    "〔 🎂 اطلاعات تولد شما 〕\n\n"
                    f"〔 📅 تاریخ شمسی 〕→ {tavalod}\n"
                    f"〔 🌍 تاریخ میلادی 〕→ {miladi}\n"
                    f"〔 🌙 تاریخ قمری 〕→ {ghamari}\n"
                    f"〔 🕰 سن شما 〕→ {sal} سال، {mah} ماه و {roz} روز\n"
                    f"〔 🔢 تعداد روزها 〕→ {roze} روز\n"
                    f"〔 📆 روز هفته 〕→ {roz_hafte}\n"
                    f"〔 🍂 فصل تولد 〕→ {fasl_sal}\n"
                    f"〔 🐾 حیوان سال 〕→ {heyvan_sal}\n"
                    f"〔 ♏ نماد ماه 〕→ {namad_mah}\n"
                    f"〔 🕒 مانده تا تولد بعدی 〕→ {mande_tavalod} روز\n"
                    f"〔 🔄 چرخه ماه 〕→ {charkhesh_mah} ماه\n"
                    f"〔 💎 سنگ ماه 〕→ {sang_mah}\n"
                )
                await update.reply(response_text)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#فال
@bot.on_message_updates(filters.commands("فال", prefixes=""), filters.is_group)
async def get_fortune(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.codebazan.ir/fal/?type=json") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return
                data = await response.json()
                if not data.get("Ok") or not data.get("Result"):
                    await update.reply("❌ مشکلی در دریافت اطلاعات فال وجود دارد.")
                    return
                result = data["Result"]
                poem = data["Result1"]
                response_text = (
                    "〔 🔮 فال شما 〕\n\n"
                    f"〔 📜 اشعار 〕→ {poem}\n"
                    f"〔 💭 پیش‌بینی 〕→ {result}\n"
                )
                await update.reply(response_text,auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#فاصله
@bot.on_message_updates(filters.commands("فاصله", prefixes=""), filters.is_group)
async def get_distance(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        cities = update.message.text.split()[1:]
        if len(cities) != 2:
            await update.reply("❌ لطفاً دو شهر را وارد کنید.")
            return
        mabda, maghsad = cities
        async with aiohttp.ClientSession() as session:
            async with session.get(f"https://api.codebazan.ir/distance/index.php?type=json&mabda={mabda}&maghsad={maghsad}") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return
                data = await response.json()
                if data.get("ok") and data.get("result"):
                    distance = data["result"]
                    await update.reply(
                        f"〔 🌍 فاصله 〕\n\n"
                        f"〔 🏙️ مبدا 〕→ {mabda}\n"
                        f"〔 🗺️ مقصد 〕→ {maghsad}\n"
                        f"〔 📏 فاصله 〕→ {distance} کیلومتر\n"
                   ,
                   auto_delete=timer_delete)
                else:
                    await update.reply("❌ مشکلی در دریافت اطلاعات فاصله وجود دارد.")
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#دیالوگ
@bot.on_message_updates(filters.commands("دیالوگ", prefixes=""), filters.is_group)
async def get_dialog(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.codebazan.ir/dialog") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return
                dialog_data = await response.text()
                await update.reply(
                    f"〔 💬 دیالوگ 〕\n\n"
                    f" {dialog_data} ",
                    auto_delete=timer_delete
                )
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#داستان
@bot.on_message_updates(filters.commands("داستان", prefixes=""), filters.is_group)
async def get_story(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.codebazan.ir/dastan") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return
                story_data = await response.text()
                await update.reply(
                    f"〔 📖 داستان 〕\n\n"
                    f"{story_data}",
                    auto_delete=timer_delete
                )
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#بیو
@bot.on_message_updates(filters.commands("بیو", prefixes=""), filters.is_group)
async def get_bio(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.codebazan.ir/bio") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return
                bio_data = await response.text()
                await update.reply(
                    f"〔 🔍 بیو 〕\n\n"
                    f"{bio_data}",
                    auto_delete=timer_delete
                )
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#برعکس
@bot.on_message_updates(filters.commands("برعکس", prefixes=""), filters.is_group)
async def reverse_text(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        text_to_reverse = update.text.split(" ", 1)[1] if len(update.text.split(" ", 1)) > 1 else ""
        if not text_to_reverse:
            await update.reply("❌ لطفاً متنی برای برعکس کردن وارد کنید.")
            return
        async with aiohttp.ClientSession() as session:
            async with session.get(f"https://api.pamickweb.ir/API/strrev.php?text={text_to_reverse}") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return
                reversed_text = await response.text()
                await update.reply(
                    f"〔 🔁 برعکس متن 〕\n\n"
                    f"{reversed_text}",
                    auto_delete=timer_delete
                )
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#سخن
@bot.on_message_updates(filters.commands("سخن", prefixes=""), filters.is_group)
async def get_speech(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.pamickweb.ir/API/bozorg.php") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return
                data = await response.text()
                await update.reply(
                    f"〔 📜 سخن آموزنده 〕\n\n"
                    f"{data}",
                    auto_delete=timer_delete
                )
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#جوک
@bot.on_message_updates(filters.commands("جوک", prefixes=""), filters.is_group)
async def get_joke(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.pamickweb.ir/API/joke.php") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return
                data = await response.text()
                await update.reply(
                    f"〔 😂 جوک 〕\n\n"
                    f"{data}",
                    auto_delete=timer_delete
                )
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#فونت
@bot.on_message_updates(filters.commands("فونت", prefixes=""), filters.is_group)
async def get_fonts(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        if not update.text or len(update.text.split()) < 2:
            await update.reply("❌ لطفاً کلمه‌ای برای دریافت فونت وارد کنید.\nمثال: فونت Hello")
            return
        input_text = update.text.split(" ", 1)[1]
        if not input_text.isascii():
            await update.reply("❌ لطفاً فقط کلمات انگلیسی وارد کنید.")
            return
        async with aiohttp.ClientSession() as session:
            async with session.get(f"https://api.pamickweb.ir/API/FontEn.php?Text={input_text}") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return
                fonts = await response.text()
                fonts_list = fonts.splitlines()
                formatted_fonts = "\n".join(
                    [f"〔 {i+1} 〕 {font}" for i, font in enumerate(fonts_list)]
                )
                await update.reply(
                    f"〔 🎨 لیست فونت‌ها برای کلمه '{input_text}' 〕\n\n"
                    f"{formatted_fonts}",
                    auto_delete=timer_delete
                )
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#پروکسی
@bot.on_message_updates(filters.commands("پروکسی", prefixes=""), filters.is_group)
async def get_proxy(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        update.reply_message_id
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.pamickweb.ir/API/proxy.php") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return
                data = await response.json()
                if not data.get("ok") or not data.get("mtproto") or not data.get("socks5"):
                    await update.reply("❌ مشکلی در دریافت اطلاعات پروکسی وجود دارد.")
                    return
                mtproto = data["mtproto"]
                mtproto_url = mtproto.get("url", "نامشخص")
                mtproto_country = mtproto.get("country", "ناشناخته")
                mtproto_ping = mtproto.get("ping", "نامشخص")
                socks5 = data["socks5"]
                socks5_url = socks5.get("url", "نامشخص")
                socks5_country = socks5.get("country", "ناشناخته")
                socks5_ping = socks5.get("ping", "نامشخص")
                response_text = (
                    "〔 🌐 لیست پروکسی‌ها 〕\n\n"
                    "〔 🛡️ MTProto 〕\n"
                    f"🌍 کشور → {mtproto_country}\n"
                    f"⚡ پینگ → {mtproto_ping}\n"
                    f"🔗 لینک → [اتصال به پروکسی]({mtproto_url})\n\n"
                    "〔 🧦 SOCKS5 〕\n"
                    f"🌍 کشور → {socks5_country}\n"
                    f"⚡ پینگ → {socks5_ping}\n"
                    f"🔗 لینک → [اتصال به پروکسی]({socks5_url})"
                )
                await update.reply(response_text, parse_mode="markdown",auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#ذکر
@bot.on_message_updates(filters.commands("ذکر", prefixes=""), filters.is_group)
async def get_zekr(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.pamickweb.ir/API/zekr.php") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return
                data = await response.json()
                if not data.get("ok") or not data.get("Result"):
                    await update.reply("❌ مشکلی در دریافت ذکر وجود دارد.")
                    return
                zekr = data["Result"].get("zekr", "نامشخص")
                persian_meaning = data["Result"].get("persian", "نامشخص")
                info = data["Result"].get("info", "اطلاعاتی در دسترس نیست.")
                response_text = (
                    "〔 📿 ذکر روز 〕\n\n"
                    f"〔 ✨ ذکر عربی 〕→ {zekr}\n"
                    f"〔 📖 معنی فارسی 〕→ {persian_meaning}\n"
                    f"〔 ℹ️ توضیحات 〕→ {info}\n"
                )
                await update.reply(response_text,auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#استخاره
@bot.on_message_updates(filters.commands("استخاره", prefixes=""), filters.is_group)
async def get_esteghareh(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.pamickweb.ir/API/stekhareh.php") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return         
                data = await response.json()
                if not data.get("ok") or not data.get("Results") or not data["Results"].get("link"):
                    await update.reply("❌ مشکلی در دریافت اطلاعات استخاره وجود دارد.")
                    return
                image_link = data["Results"]["link"]
                file_name = "estekhareh.jpg"
                async with session.get(image_link) as img_response:
                    if img_response.status == 200:
                        with open(file_name, "wb") as f:
                            f.write(await img_response.read())
                        await update.reply_document(document=file_name, caption="〔 📖 نتیجه استخاره شما 〕",auto_delete=timer_delete)
                        os.remove(file_name)
                    else:
                        await update.reply("❌ مشکلی در دانلود تصویر پیش آمد.")
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#روز
@bot.on_message_updates(filters.commands("روز", prefixes=""), filters.is_group)
async def get_day_info(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.pamickweb.ir/API/time.php") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return
                data = await response.json()
                if not data.get("ok") or not data.get("result"):
                    await update.reply("❌ مشکلی در دریافت اطلاعات وجود دارد.")
                    return
                result = data["result"]
                shamsi_date = result["خورشیدی"]["text"]
                miladi_date = result["میلادی"]["text"]
                ghamari_date = result["قمری"]["text"]
                zodiac_sign = result.get("برج فلکی", "نامشخص")
                zodiac_emoji = ZODIAC_SIGNS.get(zodiac_sign, "🌌")
                response_text = (
                    "〔 📆 اطلاعات روز 〕\n\n"
                    f"〔 ☀️ تاریخ خورشیدی 〕→ {shamsi_date}\n"
                    f"〔 🌍 تاریخ میلادی 〕→ {miladi_date}\n"
                    f"〔 🌙 تاریخ قمری 〕→ {ghamari_date}\n"
                    f"〔 {zodiac_emoji} برج فلکی 〕→ {zodiac_sign}\n"
                )
                await update.reply(response_text,auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#تاریخ
@bot.on_message_updates(filters.commands("تاریخ", prefixes=""), filters.is_group)
async def get_date_info(update: Updates):
    try:
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.pamickweb.ir/API/time2.php") as response:
                if response.status != 200:
                    await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                    return          
                data = await response.json()
                if not data.get("ok") or not data.get("results"):
                    await update.reply("❌ مشکلی در دریافت اطلاعات وجود دارد.")
                    return
                result = data["results"][0]
                time = result.get("time", "نامشخص")
                irandate = result.get("irandate", "نامشخص")
                englishdate = result.get("englishdate", "نامشخص")
                today = result.get("today", "نامشخص")
                animal = result.get("Animal", "نامشخص")
                fsl = result.get("fsl", "نامشخص")
                month = result.get("month", "نامشخص")
                daytoyear = result.get("daytoyear", "نامشخص")
                morning_afternoon = result.get("morning-or-afternon", "نامشخص")
                timezone = result.get("timezone", "نامشخص")
                month_emoji = MONTH_EMOJIS.get(month, "📅")
                animal_emoji = ANIMAL_EMOJIS.get(animal, "🐾")
                response_text = (
                    "〔 📆 اطلاعات تاریخ و زمان 〕\n\n"
                    f"〔 ⏰ زمان 〕→ {time}\n"
                    f"〔 🗓️ تاریخ شمسی 〕→ {irandate}\n"
                    f"〔 📅 تاریخ میلادی 〕→ {englishdate}\n"
                    f"〔 📖 روز هفته 〕→ {today}\n"
                    f"〔 {animal_emoji} حیوان سال 〕→ {animal}\n"
                    f"〔 {month_emoji} ماه 〕→ {month}\n"
                    f"〔 ❄️ فصل 〕→ {fsl}\n"
                    f"〔 📋 روز از سال 〕→ {daytoyear}\n"
                    f"〔 🌞 صبح/عصر 〕→ {morning_afternoon}\n"
                    f"〔 🌐 منطقه زمانی 〕→ {timezone}\n"
                )
                await update.reply(response_text,auto_delete=timer_delete)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {e}")

#owener_chat
@bot.on_message_updates(filters.commands("سازنده",prefixes=""),filters.is_group)
async def owemer_chat(update: Updates):
	group_data = get_group_data(update.object_guid)
	timer_delete = group_data.get("timer_delete", 30)
	info = await bot.get_info(object_guid=data["admin_guid"])
	if info.user.first_name:
		name = info.user.first_name
	elif info.user.last_name:
		name = info.user.last_name
	elif info.user.username:
		name = "@"+info.user.username
	else:
		name = "بدون نام"
	await update.reply(f"[{name}]({data['admin_guid']})",auto_delete=timer_delete)

#mute_delete_message
@bot.on_message_updates(filters.is_group)
async def mute_delete_messages(update: Updates):
	    group_data = get_group_data(update.object_guid)
	    if update.author_guid in group_data["mute"]:
	    	await update.delete()

async def extract_guid_list(update, command, timer_delete):
    guids = []
    if update.reply_message_id:
        msg = await bot.get_messages_by_id(object_guid=update.object_guid, message_ids=[update.reply_message_id])
        guids.append(msg.messages[0].author_object_guid)
    if command in update.text:
        try:
            args = update.text.split(command, 1)[1].strip().split()
            for arg in args:
                if arg.startswith("u0"):
                    guids.append(arg)
                if arg.startswith("@"):
                	guide = await bot.get_info(username=arg.strip("@"))
                	guids.append(guide.user.user_guid)
        except IndexError:
            pass
    if not guids:
        await update.reply("❗️- لطفاً ریپلای کنید یا GUID/یوزرنیم وارد کنید!", auto_delete=timer_delete)
        return None
    return guids

#anti_spam
@bot.on_message_updates(filters.is_group)
async def anti_spam(update: Updates):
    user_guid = update.author_guid
    group_guid = update.object_guid
    current_time = datetime.now()
    if user_guid not in spam_data:
        spam_data[user_guid] = {"timestamps": []}
    spam_data[user_guid]["timestamps"].append(current_time)
    spam_data[user_guid]["timestamps"] = [
        timestamp for timestamp in spam_data[user_guid]["timestamps"]
        if current_time - timestamp <= timedelta(seconds=SPAM_TIMEFRAME)
    ]
    if len(spam_data[user_guid]["timestamps"]) > SPAM_LIMIT:
        try:
            await bot.ban_group_member(group_guid, user_guid)
            await update.reply(f"🚫 کاربر به دلیل اسپم حذف شد!")
        except Exception as e:
            await update.reply(f"⚠️ خطا در حذف کاربر: {e}")
        del spam_data[user_guid]

#mute
@bot.on_message_updates(filters.commands("سکوت", prefixes=""), filters.is_group)
async def mute_user(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        guids = await extract_guid_list(update, "سکوت", timer_delete)
        if not guids:
            return
        muted_users = []
        already_muted = []
        for guid in guids:
            if guid not in group_data["mute"]:
                group_data["mute"].append(guid)
                muted_users.append(guid)
            else:
                already_muted.append(guid)
        save_data(data)
        response = "🔇 **نتیجه عملیات سکوت:**\n\n"
        if muted_users:
            muted_names = [f"「{await format_user_name(g)}」" for g in muted_users]
            response += f"✅ کاربران زیر در لیست سکوت قرار گرفتند:\n" + "、".join(muted_names) + "\n"
        if already_muted:
            already_names = [f"「{await format_user_name(g)}」" for g in already_muted]
            response += f"⚠️ کاربران زیر قبلاً در سکوت بودند:\n" + "、".join(already_names)
        await update.reply(response, auto_delete=timer_delete)

#unmute
@bot.on_message_updates(filters.commands("حذف سکوت", prefixes=""), filters.is_group)
async def unmute_user(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        guids = await extract_guid_list(update, "حذف سکوت", timer_delete)
        if not guids:
            return
        unmuted_users = []
        not_muted = []
        for guid in guids:
            if guid in group_data["mute"]:
                group_data["mute"].remove(guid)
                unmuted_users.append(guid)
            else:
                not_muted.append(guid)
        save_data(data)
        response = "🔊 **نتیجه عملیات حذف سکوت:**\n\n"
        if unmuted_users:
            unmuted_names = [f"「{await format_user_name(g)}」" for g in unmuted_users]
            response += f"✅ کاربران زیر از سکوت خارج شدند:\n" + "、".join(unmuted_names) + "\n"
        if not_muted:
            not_muted_names = [f"「{await format_user_name(g)}」" for g in not_muted]
            response += f"⚠️ کاربران زیر در لیست سکوت نبودند:\n" + "、".join(not_muted_names)
        await update.reply(response, auto_delete=timer_delete)

#moaf
@bot.on_message_updates(filters.commands("معاف", prefixes=""), filters.is_group)
async def exempt_user(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        guids = await extract_guid_list(update, "معاف", timer_delete)
        if not guids:
            return
        exempted_users = []
        already_exempted = []
        for guid in guids:
            if guid not in group_data["moaf"]:
                group_data["moaf"].append(guid)
                exempted_users.append(guid)
            else:
                already_exempted.append(guid)
        save_data(data)
        response = "🟢 **نتیجه عملیات معاف:**\n\n"
        if exempted_users:
            exempted_names = [f"「{await format_user_name(g)}」" for g in exempted_users]
            response += f"✅ کاربران زیر به لیست معاف افزوده شدند:\n" + "、".join(exempted_names) + "\n"
        if already_exempted:
            already_names = [f"「{await format_user_name(g)}」" for g in already_exempted]
            response += f"⚠️ کاربران زیر قبلاً در لیست معاف بودند:\n" + "、".join(already_names)
        await update.reply(response, auto_delete=timer_delete)

#unmoaf
@bot.on_message_updates(filters.commands("حذف معاف", prefixes=""), filters.is_group)
async def remove_exempt_user(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        guids = await extract_guid_list(update, "حذف معاف", timer_delete)
        if not guids:
            return
        removed_exempted = []
        not_exempted = []
        for guid in guids:
            if guid in group_data["moaf"]:
                group_data["moaf"].remove(guid)
                removed_exempted.append(guid)
            else:
                not_exempted.append(guid)
        save_data(data)
        response = "⚪ **نتیجه عملیات حذف معاف:**\n\n"
        if removed_exempted:
            removed_names = [f"「{await format_user_name(g)}」" for g in removed_exempted]
            response += f"✅ کاربران زیر از لیست معاف حذف شدند:\n" + "、".join(removed_names) + "\n"
        if not_exempted:
            not_exempted_names = [f"「{await format_user_name(g)}」" for g in not_exempted]
            response += f"⚠️ کاربران زیر در لیست معاف نبودند:\n" + "、".join(not_exempted_names)
        await update.reply(response, auto_delete=timer_delete)

#kill
@bot.on_message_updates(filters.commands("کیل", prefixes=""), filters.is_group)
async def add_kill(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        guids = await extract_guid_list(update, "کیل", timer_delete)
        if not guids:
            return
        killed_users = []
        already_killed = []
        for guid in guids:
            if guid not in group_data["kill"]:
                group_data["kill"].append(guid)
                killed_users.append(guid)
                try:
                    await bot.ban_group_member(update.object_guid, guid)
                except Exception:
                    pass
            else:
                already_killed.append(guid)
        save_data(data)
        response = "❌ **نتیجه عملیات کیل:**\n\n"
        if killed_users:
            killed_names = [f"「{await format_user_name(g)}」" for g in killed_users]
            response += f"✅ کاربران زیر به لیست کیل افزوده شدند و در صورت حضور در گروه بن شدند:\n" + "、".join(killed_names) + "\n"
        if already_killed:
            already_names = [f"「{await format_user_name(g)}」" for g in already_killed]
            response += f"⚠️ کاربران زیر قبلاً در لیست کیل بودند:\n" + "、".join(already_names)
        await update.reply(response, auto_delete=timer_delete)

#unkill
@bot.on_message_updates(filters.commands("حذف کیل", prefixes=""), filters.is_group)
async def remove_kill(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        guids = await extract_guid_list(update, "حذف کیل", timer_delete)
        if not guids:
            return
        removed_killed = []
        not_in_kill = []
        for guid in guids:
            if guid in group_data["kill"]:
                group_data["kill"].remove(guid)
                removed_killed.append(guid)
            else:
                not_in_kill.append(guid)
        save_data(data)
        response = "🗑️ **نتیجه عملیات حذف کیل:**\n\n"
        if removed_killed:
            removed_names = [f"「{await format_user_name(g)}」" for g in removed_killed]
            response += f"✅ کاربران زیر از لیست کیل حذف شدند:\n" + "、".join(removed_names) + "\n"
        if not_in_kill:
            not_in_kill_names = [f"「{await format_user_name(g)}」" for g in not_in_kill]
            response += f"⚠️ کاربران زیر در لیست کیل نبودند:\n" + "、".join(not_in_kill_names)
        await update.reply(response, auto_delete=timer_delete)

#get_name
async def format_user_name(guid):
    try:
        user = await bot.get_info(guid)
        if user.user.first_name:
            return user.user.first_name
        elif user.user.last_name:
            return user.user.last_name
        elif user.user.username:
            return f"@{user.user.username}"
        else:
            return "ناشناس"
    except:
        return "ناشناس"

#تنظیم_ولوم
@bot.on_message_updates(filters.commands(["ولوم"], prefixes=""), filters.is_group)
async def set_group_volume(update: Updates):
	    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
		    group_id = update.object_guid
		    try:
		        volume = int(update.text.split("ولوم")[1].strip())
		        if not (0 <= volume <= 100):
		            await update.reply("❌ مقدار ولوم باید بین 0 تا 100 باشد.")
		            return
		        group_data = get_group_data(group_id)
		        group_data["volume"] = volume
		        save_data(data)
		        await update.reply(f"🔊 ولوم این گروه به {volume}% تنظیم شد.")
		    except ValueError:
		        await update.reply("❌ لطفاً مقدار ولوم را به درستی وارد کنید.")
		    except Exception as e:
		        await update.reply(f"⚠️ خطایی رخ داد: {e}")

@bot.on_message_updates(filters.commands(["پخش"], prefixes=""), filters.is_group)
async def play_music(update: Updates):
    try:
        # بررسی مجوز ادمین
        if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
            group_id = update.object_guid
            group_data = get_group_data(group_id)
            volume = group_data.get("volume", 100)

            # پخش موزیک با ریپلای
            if update.reply_message_id:
                try:
                    replys = await bot.get_messages_by_id(group_id, [update.reply_message_id])
                    if replys.messages[0].file_inline:
                        await update.reply("📤 در حال دانلود موزیک...")
                        input_path = f"{group_id}_input.wav"
                        output_path = f"{group_id}_output.wav"
                        # دانلود فایل صوتی
                        await bot.download(replys.messages[0].file_inline, save_as=input_path)

                        # تنظیم ولوم اگر کمتر از ۱۰۰ باشد
                        if volume < 100:
                            if adjust_volume(input_path, output_path, volume):
                                await bot.voice_chat_player(group_id, output_path)
                                await update.reply(f"🎵 موزیک با موفقیت پخش شد با ولوم {volume}%.")
                            else:
                                await update.reply("❌ مشکلی در تنظیم ولوم وجود دارد.")
                        else:
                            # پخش مستقیم فایل اگر ولوم ۱۰۰ باشد
                            await bot.voice_chat_player(group_id, input_path)
                            await update.reply("🎵 موزیک با موفقیت پخش شد.")
                    else:
                        await update.reply("❌ لطفاً روی یک فایل صوتی ریپلای کنید.")
                except Exception as e:
                    print(f"⚠️ خطا در پردازش فایل صوتی: {e}")
                    await update.reply("❌ مشکلی در پردازش فایل صوتی رخ داد.")
                return

            # پخش موزیک رندوم (بدون تغییر)
            if update.text.strip() == "پخش رندوم":
                await update.reply("⏳ در حال دریافت موزیک رندوم...")
                async with aiohttp.ClientSession() as session:
                    async with session.get("https://api-free.ir/api/music") as response:
                        if response.status != 200:
                            await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                            return
                        data = await response.json()
                        if data.get("ok") and data.get("result"):
                            title = data["result"]["title"]
                            song_url = data["result"]["song"]

                            if volume == 100:
                                await bot.voice_chat_player(group_id, song_url)
                                await update.reply(f"🎵 موزیک رندوم ({title}) پخش شد.")
                            else:
                                input_path = f"{group_id}_input.wav"
                                output_path = f"{group_id}_output.wav"
                                async with session.get(song_url) as song_response:
                                    with open(input_path, "wb") as file:
                                        file.write(await song_response.read())

                                if adjust_volume(input_path, output_path, volume):
                                    await bot.voice_chat_player(group_id, output_path)
                                    await update.reply(f"🎵 موزیک رندوم ({title}) با ولوم {volume}% پخش شد.")
                                else:
                                    await update.reply("❌ مشکلی در تنظیم ولوم وجود دارد.")
                        else:
                            await update.reply("❌ موزیک رندوم یافت نشد.")
                return

            # پخش موزیک با جستجو (بخش تغییر یافته)
            if update.text.strip().startswith("پخش "):
                search_query = update.text.split("پخش")[1].strip()
                if not search_query:
                    await update.reply("❌ لطفاً بعد از دستور `پخش`، نام موزیک یا کلمه‌ای وارد کنید.")
                    return
                await update.reply(f"⏳ در حال جستجوی موزیک برای '{search_query}'...")
                async with aiohttp.ClientSession() as session:
                    # تغییر اصلی اینجاست:
                    async with session.get(f"https://hossein-43950.liara.run/musicall.php?query={search_query}") as response:
                        if response.status != 200:
                            await update.reply("❌ مشکلی در ارتباط با سرور پیش آمد.")
                            return
                        data = await response.json()
                        # تغییر در نحوه دسترسی به داده‌ها
                        if data.get("data", {}).get("dawnload_link"):
                            title = data["data"]["title"]
                            song_url = data["data"]["dawnload_link"]

                            if volume == 100:
                                await bot.voice_chat_player(group_id, song_url)
                                await update.reply(f"🎵 موزیک برای '{title}' پخش شد.")
                            else:
                                input_path = f"{group_id}_input.wav"
                                output_path = f"{group_id}_output.wav"
                                async with session.get(song_url) as mp3_response:
                                    with open(input_path, "wb") as file:
                                        file.write(await mp3_response.read())

                                if adjust_volume(input_path, output_path, volume):
                                    await bot.voice_chat_player(group_id, output_path)
                                    await update.reply(f"🎵 موزیک برای '{title}' با ولوم {volume}% پخش شد.")
                                else:
                                    await update.reply("❌ مشکلی در تنظیم ولوم وجود دارد.")
                        else:
                            await update.reply("❌ موزیک یافت نشد.")
    except Exception as e:
        print(f"⚠️ خطا: {e}")
        await update.reply("❌ مشکلی رخ داد. لطفاً دوباره تلاش کنید.")

# تابع تغییر ولوم
def adjust_volume(input_path, output_path, volume_percent):
    try:
        audio_data, sample_rate = sf.read(input_path)
        volume_factor = volume_percent / 100.0
        audio_data = np.clip(audio_data * volume_factor, -1.0, 1.0)
        sf.write(output_path, audio_data, sample_rate)
        return True
    except Exception as e:
        print(f"⚠️ خطا در تغییر ولوم: {e}")
        return False

#قطع موزیک
@bot.on_message_updates(filters.commands("قطع",prefixes=""),filters.is_group)
async def end_music(update: Updates):
    	try:
    		if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    		await update.reply("🔇 موزیک قطع شد.")
	    		await bot.voice_chat_player(update.object_guid, "https://sedatoseda.com/wp-content/uploads/fartbumtrumpetpoop-99028.mp3")
    	except Exception as e:
    		await update.reply("❌ مشکلی پیش آمد. لطفاً دوباره تلاش کنید.")

#set_wellcome
@bot.on_message_updates(filters.commands("تنظیم خوشامدگویی", prefixes=""), filters.is_group)
async def toggle_welcome(update: Updates):
    try:
        if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
            group_data = get_group_data(update.object_guid)
            timer = group_data.get("timer_delete", 30)
            if not update.reply_message_id:
                await update.reply("❗️ لطفاً روی پیام خوشامدگویی ریپلای کنید.", auto_delete=timer)
                return
            replied_message = await bot.get_messages_by_id(
                object_guid=update.object_guid,
                message_ids=[update.reply_message_id]
            )
            welcome_text = replied_message.messages[0].text
            group_data["welcome_message"] = welcome_text
            save_data(data)
            await update.reply("✔️ - متن خوشامدگویی تنظیم شد〔💬〕", auto_delete=timer)
    except Exception as e:
    	print(e)

#set_farwell
@bot.on_message_updates(filters.commands("تنظیم خداحافظی", prefixes=""), filters.is_group)
async def toggle_farewell(update: Updates):
    try:
        if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
            group_data = get_group_data(update.object_guid)
            timer = group_data.get("timer_delete", 30)
            if not update.reply_message_id:
                await update.reply("❗️ لطفاً روی پیام خداحافظی ریپلای کنید.", auto_delete=timer)
                return
            replied_message = await bot.get_messages_by_id(
                object_guid=update.object_guid,
                message_ids=[update.reply_message_id]
            )
            farewell_text = replied_message.messages[0].text
            group_data["farewell_message"] = farewell_text
            save_data(data)
            await update.reply("✔️ - متن خداحافظی تنظیم شد〔💬〕", auto_delete=timer)
    except Exception as e:
    	print(e)

def replace_placeholders(text, user_name=None, group_name=None):
    from datetime import datetime
    current_time = datetime.now().strftime("%H:%M")
    current_date = datetime.now().strftime("%Y-%m-%d")
    replacements = {
        "#ساعت": current_time,
        "#نام": user_name or "کاربر",
        "#تاریخ": current_date,
        "#اسم_گروه": group_name or "گروه"
    }
    for placeholder, value in replacements.items():
        text = text.replace(placeholder, value)
    return text

@bot.on_message_updates(filters.is_event, filters.is_group)
async def handle_group_events(update: Updates):
    group_guid = update.object_guid
    group_data = get_group_data(group_guid)
    filters_status = group_data.get("filters_status", {})
    event_data = update.event_data
    try:
        group_info = await bot.get_info(group_guid)
        group_name = group_info.group.group_title or "گروه"
    except Exception:
        group_name = "گروه"
    user_guid = event_data.performer_object.object_guid
    if not user_guid or user_guid == "null":
        return
    try:
        user_info = await bot.get_info(user_guid)
        user_name = get_user_display_name(user_info)
    except Exception:
        user_name = "کاربر ناشناس"
    if event_data["type"] == "JoinedGroupByLink" and filters_status.get("wellcome", False):
        welcome_message = group_data.get("welcome_message", "👋 به گروه خوش آمدید!")
        formatted_welcome = replace_placeholders(
            welcome_message, user_name=user_name, group_name=group_name
        )
        await update.reply(formatted_welcome)
        await update.delete()
    elif event_data["type"] == "LeaveGroup" and filters_status.get("farewell", False):
        farewell_message = group_data.get("farewell_message", "👋 خداحافظ و موفق باشی!")
        formatted_farewell = replace_placeholders(
            farewell_message, user_name=user_name, group_name=group_name
        )
        await update.reply(formatted_farewell)
        await update.delete()

#groups_all
@bot.on_message_updates(filters.commands("گروه ها", prefixes=""), filters.is_group)
async def list_detailed_groups(update: Updates):
    try:
        group_guids = [key for key in data.keys() if key.startswith("g0")]
        if not group_guids:
            await update.reply("❗️ ربات در هیچ گروهی فعالیت ندارد یا داده‌ای ذخیره نشده است.", auto_delete=10)
            return
        group_details = []
        for guid in group_guids:
            try:
                group_info = await bot.get_info(object_guid=guid)
                group_title = group_info.group.group_title
                member_count = group_info.group.count_members
                daily_stats = data[guid].get("daily_stats", {})
                total_messages = daily_stats.get("total_messages", 0)
                group_details.append(
                    f"🔸 نام گروه: 「{group_title}」\n"
                    f"👥 تعداد اعضا: 「{member_count}」\n"
                    f"📨 تعداد پیام‌ها: 「{total_messages}」\n"
                    f"🆔 شناسه گروه: 「{guid}」"
                )
            except Exception as e:
                group_details.append(f"🔸 شناسه گروه: 「{guid}」\n⚠️ اطلاعات این گروه یافت نشد!")
        file_content = "✨ لیست گروه‌های فعال ربات:\n\n" + "\n\n".join(group_details)
        file_path = "group_list.txt"
        with open(file_path, "w", encoding="utf-8") as file:
            file.write(file_content)
        await update.reply_document(
            document=file_path, 
            caption="📄 لیست گروه‌های فعال ربات"
        )
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        await update.reply(f"⚠️ خطا در پردازش درخواست: {str(e)}", auto_delete=10)

#groups_list_private
@bot.on_message_updates(filters.commands("گروه ها", prefixes=""), filters.is_private)
async def detailed_groups(update: Updates):
    if update.author_guid != data.get("admin_guid"):
        return
    try:
        group_guids = [key for key in data.keys() if key.startswith("g0")]
        if not group_guids:
            await update.reply("❗️ ربات در هیچ گروهی فعالیت ندارد یا داده‌ای ذخیره نشده است.", auto_delete=10)
            return
        group_details = []
        for guid in group_guids:
            try:
                group_info = await bot.get_info(object_guid=guid)
                group_title = group_info.group.group_title
                member_count = group_info.group.count_members
                daily_stats = data[guid].get("daily_stats", {})
                total_messages = daily_stats.get("total_messages", 0)
                expiry = data[guid].get("subscription_expiry", None)
                if expiry:
                    expiry_time = datetime.fromisoformat(expiry)
                    remaining_time = expiry_time - datetime.now()
                    if remaining_time.total_seconds() > 0:
                        remaining_time_str = str(remaining_time).split('.')[0]
                    else:
                        remaining_time_str = "❌ اشتراک تمام شده"
                else:
                    remaining_time_str = "❌ اشتراک فعال نیست"
                group_details.append(
                    f"🔸 شماره: {len(group_details) + 1}\n"
                    f"📛 نام گروه: 「{group_title}」\n"
                    f"👥 تعداد اعضا: 「{member_count}」\n"
                    f"📨 تعداد پیام‌ها: 「{total_messages}」\n"
                    f"⏳ زمان باقی‌مانده از اشتراک: 「{remaining_time_str}」\n"
                    f"🆔 شناسه گروه: 「{guid}」"
                )
            except Exception:
                group_details.append(
                    f"🔸 شماره: {len(group_details) + 1}\n"
                    f"⚠️ اطلاعات گروه قابل بازیابی نیست.\n"
                    f"🆔 شناسه گروه: 「{guid}」"
                )
        max_message_size = 4000
        current_message = "✨ لیست گروه‌های فعال ربات:\n\n"
        messages = []
        for detail in group_details:
            if len(current_message) + len(detail) + 2 > max_message_size:
                messages.append(current_message.strip())
                current_message = detail + "\n\n"
            else:
                current_message += detail + "\n\n"
        if current_message.strip():
            messages.append(current_message.strip())
        data["last_group_list"] = group_guids
        save_data(data)
        for message in messages:
            await update.reply(message)
    except Exception as e:
        await update.reply(f"⚠️ خطا در پردازش درخواست: {str(e)}", auto_delete=10)

#charje_group
@bot.on_message_updates(filters.commands("شارژ گروه", prefixes=""), filters.is_private)
async def charge_group(update: Updates):
    if update.author_guid != data.get("admin_guid"):
        return
    try:
        if "last_group_list" not in data or not data["last_group_list"]:
            await update.reply("❗️ لیستی از گروه‌ها موجود نیست. ابتدا دستور `گروه ها` را اجرا کنید.", auto_delete=10)
            return
        args = update.text.split("شارژ گروه", maxsplit=1)[1].strip()
        if not args:
            await update.reply("❗️ لطفاً شماره گروه و زمان شارژ را وارد کنید.\nمثال: `شارژ گروه 1 5 روز 3 ساعت`")
            return
        parts = args.split(maxsplit=1)
        if len(parts) < 2 or not parts[0].isdigit():
            await update.reply("❗️ لطفاً شماره گروه و زمان شارژ را به درستی وارد کنید.\nمثال: `شارژ گروه 1 5 روز 3 ساعت`")
            return
        group_number = int(parts[0]) - 1
        if group_number < 0 or group_number >= len(data["last_group_list"]):
            await update.reply("❗️ شماره گروه واردشده معتبر نیست.")
            return
        time_args = parts[1]
        time_delta = timedelta()
        if "روز" in time_args:
            days = int(time_args.split("روز")[0].strip())
            time_delta += timedelta(days=days)
            time_args = time_args.split("روز", maxsplit=1)[1].strip()
        if "ساعت" in time_args:
            hours = int(time_args.split("ساعت")[0].strip())
            time_delta += timedelta(hours=hours)
            time_args = time_args.split("ساعت", maxsplit=1)[1].strip()
        if "دقیقه" in time_args:
            minutes = int(time_args.split("دقیقه")[0].strip())
            time_delta += timedelta(minutes=minutes)
            time_args = time_args.split("دقیقه", maxsplit=1)[1].strip()
        if "ثانیه" in time_args:
            seconds = int(time_args.split("ثانیه")[0].strip())
            time_delta += timedelta(seconds=seconds)
        group_guid = data["last_group_list"][group_number]
        new_expiry = datetime.now() + time_delta
        if group_guid not in data:
            data[group_guid] = {}
        data[group_guid]["subscription_expiry"] = new_expiry.isoformat()
        save_data(data)
        await bot.send_message(
        	object_guid=group_guid,
        	text=f"⏰️〕شارژ گروه توسط سازنده به مقدار〔{str(time_delta).split('.')[0]}〕افزوده شد."
        	)
        await update.reply(f"✅ شارژ گروه با موفقیت تمدید شد.\n⏳ زمان جدید: {str(time_delta).split('.')[0]}")
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {str(e)}")

#filter_group_eshtrack
@bot.on_message_updates(filters.is_group)
async def handle_new_message(message: Updates):
    try:
        now = datetime.now()
        group_guid = message.object_guid
        if not group_guid.startswith("g0"):
            return
        group_data = data.get(group_guid)
        if not group_data:
            return
        expiry = group_data.get("subscription_expiry")
        if expiry and datetime.fromisoformat(expiry) <= now:
            await bot.send_message(
                object_guid=group_guid,
                text="""
👋🏽〕ربات گروه را ترک می‌کند.
🔻〕توضیحات:
🗨〕اشتراک شما به پایان رسید. برای خرید اشتراک به پیوی سازنده مراجعه کنید.
                """
            )
            await bot.leave_group(group_guid)
            del data[group_guid]
            save_data(data)
    except Exception as e:
        print(f"⚠️ خطا در بررسی اشتراک: {str(e)}")

#group_leave
@bot.on_message_updates(filters.commands("ترک گروه", prefixes=""), filters.is_private)
async def leave_selected_groups(update: Updates):
    if update.author_guid != data.get("admin_guid"):
        return
    try:
        if "last_group_list" not in data or not data["last_group_list"]:
            await update.reply("❗️ لیستی از گروه‌ها برای ترک موجود نیست. ابتدا دستور `گروه ها` را اجرا کنید.", auto_delete=10)
            return
        args = update.text.split("ترک گروه", maxsplit=1)[1].strip()
        if not args:
            await update.reply("❗️ لطفاً شماره گروه‌ها و علت ترک را وارد کنید.")
            return
        parts = args.split("علت", maxsplit=1)
        if len(parts) < 2 or not parts[0].strip() or not parts[1].strip():
            await update.reply("❗️ لطفاً شماره گروه‌ها و علت ترک را به درستی وارد کنید.\nمثال: `ترک گروه 1 2 علت فعالیت کم گروه`")
            return
        numbers = parts[0].strip().split()
        reason = parts[1].strip()
        success = []
        failed = []
        for number in numbers:
            try:
                index = int(number) - 1
                group_guid = data["last_group_list"][index]
                await bot.send_message(
                    object_guid=group_guid,
                    text=f"""
👋🏽〕ربات گروه را ترک میکند.
🔻〕توضیحات سازنده:
🗨〕{reason}
                    """
                )
                await bot.leave_group(group_guid)
                success.append(number)
                if group_guid in data:
                    del data[group_guid]
            except Exception:
                failed.append(number)
        save_data(data)
        response = "📤 نتایج عملیات ترک گروه‌ها:\n\n"
        if success:
            response += f"✅ گروه‌های ترک‌شده: {', '.join(success)}\n"
        if failed:
            response += f"❌ گروه‌های ناموفق: {', '.join(failed)}\n"
        await update.reply(response)
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {str(e)}")

#send_all
@bot.on_message_updates(filters.commands("ارسال همگانی", prefixes=""), filters.is_private)
async def broadcast_message(update: Updates):
    try:
        if update.author_guid == data["admin_guid"]:
	        if not update.reply_message_id:
	            await update.reply("❗️ لطفاً روی یک پیام ریپلای کنید.")
	            return
	        replied_message = await bot.get_messages_by_id(
	            object_guid=update.object_guid,
	            message_ids=[update.reply_message_id]
	        )
	        message_text = replied_message.messages[0].text
	        if not message_text:
	            await update.reply("❗️ پیام ریپلای‌شده نباید خالی باشد.", auto_delete=10)
	            return
	        group_guids = [key for key in data.keys() if key.startswith("g0")]
	        if not group_guids:
	            await update.reply("❗️ هیچ گروه فعالی یافت نشد.", auto_delete=10)
	            return
	        success_groups = []
	        failed_groups = []
	        for guid in group_guids:
	            try:
	                group_info = await bot.get_info(object_guid=guid)
	                group_title = group_info.group.group_title
	                await bot.send_message(object_guid=guid, text=message_text)
	                success_groups.append(group_title)
	            except Exception:
	                failed_groups.append(guid)
	        response = "✅ پیام همگانی با موفقیت ارسال شد.\n\n"
	        if success_groups:
	            success_list = "\n".join([f"🔹 نام گروه: 「{title}」" for title in success_groups])
	            response += f"📤 گروه‌های موفق ({len(success_groups)}):\n{success_list}\n\n"
	        if failed_groups:
	            failed_list = "\n".join([f"🔸 شناسه: 「{guid}」" for guid in failed_groups])
	            response += f"🚫 گروه‌های ناموفق ({len(failed_groups)}):\n{failed_list}\n"
	        await update.reply(response)
    except Exception as e:
	        await update.reply(f"⚠️ خطا در پردازش درخواست: {str(e)}")

#clear_group
@bot.on_message_updates(filters.commands("پاکسازی گروه ها", prefixes=""), filters.is_private)
async def clean_inactive_groups(update: Updates):
    if update.author_guid != data.get("admin_guid"):
        return
    try:
            group_guids = [key for key in data.keys() if key.startswith("g0")]           
            if not group_guids:
                await update.reply("❗️ هیچ گروهی برای بررسی یافت نشد.")
                return            
            cleaned_groups = []
            retained_groups = []
            for guid in group_guids:
                try:
                    daily_stats = data[guid].get("daily_stats", {})
                    total_messages = daily_stats.get("total_messages", 0)
                    if total_messages < 50:
                        group_info = await bot.get_info(object_guid=guid)
                        group_title = group_info.group.group_title
                        await bot.send_message(object_guid=guid, text="❗️ به علت فعالیت کم گروه، ربات این گروه را ترک می‌کند.")
                        await bot.leave_group(group_guid=guid)                        
                        cleaned_groups.append(f"〔🔹〕نام گروه: 「{group_title}」 ┇ پیام‌ها: 「{total_messages}」")
                        if guid in data:
                            del data[guid]        
                    else:
                        retained_groups.append(guid)
                except Exception as e:
                    retained_groups.append(guid)
            save_data(data)
            response = "〔✨〕 عملیات پاکسازی گروه‌ها به پایان رسید.\n\n"            
            if cleaned_groups:
                response += "〔🚫〕 گروه‌های ترک‌شده به علت فعالیت کم:\n" + "\n".join(cleaned_groups) + "\n\n"
            else:
                response += "〔✅〕 هیچ گروهی با فعالیت کمتر از ۵۰ پیام یافت نشد.\n\n"           
            response += f"〔📂〕 تعداد گروه‌های باقی‌مانده: 「{len(retained_groups)}」"
            await update.reply(response)
    except Exception as e:
        await update.reply(f"〔⚠️〕 خطا در پردازش درخواست: {str(e)}")

#set_owner
@bot.on_message_updates(filters.commands("مالک", prefixes=""), filters.is_group)
async def set_owner(update: Updates):
    if update.author_guid != data["admin_guid"]:
        await update.reply("❗️- فقط سازنده اصلی می‌تواند مالک تعیین کند.", auto_delete=5)
        return
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    guids = await extract_guid_list(update, "مالک", timer_delete)
    if not guids:
        return
    if "owners" not in group_data:
        group_data["owners"] = []
    added_names = []
    existing_names = []
    for guid in guids:
        try:
            if guid.startswith("@"):
                info = await bot.get_info(username=guid[1:])
                user_guid = info.user.user_guid
            elif guid.startswith("u0"):
                info = await bot.get_info(object_guid=guid)
                user_guid = guid
            else:
                continue
            if user_guid not in group_data["owners"]:
                group_data["owners"].append(user_guid)
                added_names.append(get_user_display_name(info))
            else:
                existing_names.append(get_user_display_name(info))
        except Exception as e:
            await update.reply(
                f"❗️- خطا در پردازش GUID: 「{guid}」\n⚠️: {str(e)}", 
                auto_delete=timer_delete
            )
    save_data(data)
    response = "〔✅〕 عملیات افزودن مالک به پایان رسید.\n\n"
    if added_names:
        names_text = "、 ".join([f"「{name}」" for name in added_names])
        response += f"〔➕〕 کاربران جدید اضافه‌شده:\n{names_text}\n\n"
    if existing_names:
        existing_text = "、 ".join([f"「{name}」" for name in existing_names])
        response += f"〔⚠️〕 کاربران زیر از قبل مالک بوده‌اند:\n{existing_text}"
    if not added_names and not existing_names:
        response = "❗️- هیچ کاربری اضافه نشد. احتمالاً همه کاربران از قبل مالک هستند."
    await update.reply(response, auto_delete=timer_delete)

#set_vije
@bot.on_message_updates(filters.commands("ویژه", prefixes=""), filters.is_group)
async def set_special(update: Updates):
    if update.author_guid not in data[update.object_guid].get("owners", []) and update.author_guid != data["admin_guid"]:
        await update.reply("❗️- فقط سازنده و مالک‌ها می‌توانند کاربر ویژه تعیین کنند.", auto_delete=5)
        return
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    guids = await extract_guid_list(update, "ویژه", timer_delete)
    if not guids:
        return
    if "special_users" not in group_data:
        group_data["special_users"] = []
    added_names = []
    for guid in guids:
        try:
            if guid.startswith("@"):
                info = await bot.get_info(username=guid[1:])
                user_guid = info.user.user_guid
            elif guid.startswith("u0"):
                info = await bot.get_info(object_guid=guid)
                user_guid = guid
            else:
                continue
            if user_guid not in group_data["special_users"]:
                group_data["special_users"].append(user_guid)
                added_names.append(get_user_display_name(info))
        except Exception as e:
            await update.reply(f"❗️- خطا در پردازش GUID: {guid}\n{str(e)}", auto_delete=timer_delete)
    save_data(data)
    if added_names:
        names_text = "، ".join(added_names)
        await update.reply(f"✅ - کاربران زیر با موفقیت به لیست ویژه اضافه شدند:\n{names_text}", auto_delete=timer_delete)
    else:
        await update.reply("❗️- هیچ کاربری اضافه نشد. احتمالاً همه کاربران از قبل ویژه هستند.", auto_delete=timer_delete)

#delete_malek
@bot.on_message_updates(filters.commands("حذف مالک", prefixes=""), filters.is_group)
async def remove_owner(update: Updates):
    if update.author_guid != data["admin_guid"]:
        await update.reply("❗️- فقط سازنده اصلی می‌تواند مالک حذف کند.", auto_delete=5)
        return
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    guids = await extract_guid_list(update, "حذف مالک", timer_delete)
    if not guids:
        return
    if "owners" not in group_data or not group_data["owners"]:
        await update.reply("❗️- لیست مالک‌ها خالی است.", auto_delete=timer_delete)
        return
    removed_names = []
    for guid in guids:
        try:
            if guid.startswith("@"):
                info = await bot.get_info(username=guid[1:])
                user_guid = info.user.user_guid
            elif guid.startswith("u0"):
                info = await bot.get_info(object_guid=guid)
                user_guid = guid
            else:
                continue
            if user_guid in group_data["owners"]:
                group_data["owners"].remove(user_guid)
                removed_names.append(get_user_display_name(info))
        except Exception as e:
            await update.reply(f"❗️- خطا در پردازش GUID: {guid}\n{str(e)}", auto_delete=timer_delete)
    save_data(data)
    if removed_names:
        names_text = "، ".join(removed_names)
        await update.reply(f"✅ - کاربران زیر با موفقیت از لیست مالک حذف شدند:\n{names_text}", auto_delete=timer_delete)
    else:
        await update.reply("❗️- هیچ کاربری حذف نشد. احتمالاً هیچ‌کدام از کاربران مالک نیستند.", auto_delete=timer_delete)

#delete_vije
@bot.on_message_updates(filters.commands("حذف ویژه", prefixes=""), filters.is_group)
async def remove_special(update: Updates):
    if update.author_guid not in data[update.object_guid].get("owners", []) and update.author_guid != data["admin_guid"]:
        await update.reply("❗️- فقط سازنده و مالک‌ها می‌توانند کاربر ویژه حذف کنند.", auto_delete=5)
        return
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    guids = await extract_guid_list(update, "حذف ویژه", timer_delete)
    if not guids:
        return
    if "special_users" not in group_data or not group_data["special_users"]:
        await update.reply("❗️- لیست کاربران ویژه خالی است.", auto_delete=timer_delete)
        return
    removed_names = []
    for guid in guids:
        try:
            if guid.startswith("@"):
                info = await bot.get_info(username=guid[1:])
                user_guid = info.user.user_guid
            elif guid.startswith("u0"):
                info = await bot.get_info(object_guid=guid)
                user_guid = guid
            else:
                continue
            if user_guid in group_data["special_users"]:
                group_data["special_users"].remove(user_guid)
                removed_names.append(get_user_display_name(info))
        except Exception as e:
            await update.reply(f"❗️- خطا در پردازش GUID: {guid}\n{str(e)}", auto_delete=timer_delete)
    save_data(data)
    if removed_names:
        names_text = "، ".join(removed_names)
        await update.reply(f"✅ - کاربران زیر با موفقیت از لیست ویژه حذف شدند:\n{names_text}", auto_delete=timer_delete)
    else:
        await update.reply("❗️- هیچ کاربری حذف نشد. احتمالاً هیچ‌کدام از کاربران ویژه نیستند.", auto_delete=timer_delete)

#list_malek
@bot.on_message_updates(filters.commands("لیست مالک", prefixes=""), filters.is_group)
async def list_owners(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    owners = group_data.get("owners", [])
    if not owners:
        await update.reply("❗️ لیست مالک‌ها خالی است.", auto_delete=timer_delete)
        return
    owner_list = []
    for owner_guid in owners:
        try:
            info = await bot.get_info(owner_guid)
            name = get_user_display_name(info)
            owner_list.append(f"🔹 {name} ┇ {owner_guid}")
        except Exception as e:
            owner_list.append(f"🔸 نامشخص ┇ {owner_guid}")
    response = "📜 لیست مالک‌ها:\n\n" + "\n".join(owner_list)
    await update.reply(response, auto_delete=timer_delete)

#list_vije
@bot.on_message_updates(filters.commands("لیست ویژه", prefixes=""), filters.is_group)
async def list_special_users(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    special_users = group_data.get("special_users", [])
    if not special_users:
        await update.reply("❗️ لیست کاربران ویژه خالی است.", auto_delete=timer_delete)
        return
    special_list = []
    for user_guid in special_users:
        try:
            info = await bot.get_info(user_guid)
            name = get_user_display_name(info)
            special_list.append(f"🔹 {name} ┇ {user_guid}")
        except Exception as e:
            special_list.append(f"🔸 نامشخص ┇ {user_guid}")
    response = "📜 لیست کاربران ویژه:\n\n" + "\n".join(special_list)
    await update.reply(response, auto_delete=timer_delete)

#clear_malek
@bot.on_message_updates(filters.commands("پاکسازی مالک", prefixes=""), filters.is_group)
async def clear_owners(update: Updates):
    if update.author_guid != data["admin_guid"]:
        await update.reply("❗️ فقط سازنده اصلی می‌تواند لیست مالک‌ها را پاک کند.")
        return
    data[update.object_guid]["owners"] = []
    save_data(data)
    await update.reply("✅ لیست مالک‌ها با موفقیت پاکسازی شد.")

#clear_vije
@bot.on_message_updates(filters.commands("پاکسازی ویژه", prefixes=""), filters.is_group)
async def clear_special_users(update: Updates):
    if update.author_guid not in data[update.object_guid]["owners"] and update.author_guid != data["admin_guid"]:
        await update.reply("❗️ فقط سازنده و مالک‌ها می‌توانند لیست کاربران ویژه را پاک کنند.")
        return
    data[update.object_guid]["special_users"] = []
    save_data(data)
    await update.reply("✅ لیست کاربران ویژه با موفقیت پاکسازی شد.")

#backup_group
@bot.on_message_updates(filters.commands("بکاپ گیری", prefixes=""), filters.is_group)
async def backup_group_data(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_guid = update.object_guid
	    group_data = get_group_data(group_guid)
	    if not group_data:
	        await update.reply("❌ اطلاعاتی برای بکاپ‌گیری یافت نشد!")
	        return
	    backup_file = f"backup_{group_guid}.json"
	    with open(backup_file, "w", encoding="utf-8") as f:
	        json.dump(group_data, f, ensure_ascii=False, indent=4)
	    try:
	        await update.reply_document(
	            document=backup_file,
	            caption=f"📦 بکاپ اطلاعات گروه: `{group_guid}`"
	        )
	    except Exception as e:
	        await update.reply(f"⚠️ خطا در ارسال فایل بکاپ: {str(e)}")
	    finally:
	        if os.path.exists(backup_file):
	            os.remove(backup_file)

#set_backup
@bot.on_message_updates(filters.commands("اجرای بکاپ", prefixes=""), filters.is_group)
async def restore_backup(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
        if not update.reply_message_id:
            await update.reply("❗️ لطفاً روی فایل بکاپ ریپلای کنید و دستور `اجرای بکاپ` را ارسال کنید.")
            return
        try:
            replied_msg = await bot.get_messages_by_id(
                object_guid=update.object_guid,
                message_ids=[update.reply_message_id]
            )
            file_inline = replied_msg.messages[0].file_inline
            if not file_inline or not file_inline.file_name.endswith(".json"):
                await update.reply("❌ لطفاً فایل صحیح (فرمت JSON) را ارسال کنید.")
                return
            await bot.download(
                file_inline=file_inline,
                save_as=file_inline.file_name
            )
        except Exception as e:
            await update.reply(f"⚠️ خطا در دریافت فایل بکاپ: {str(e)}")
            return
        try:
            with open(file_inline.file_name, "r", encoding="utf-8") as f:
                backup_data = json.load(f)
            global data
            data[update.object_guid] = backup_data
            save_data(data)
            await update.reply("✅ اطلاعات بکاپ با موفقیت بازگردانی شد و در فایل `data.json` ذخیره شد.")
        except json.JSONDecodeError:
            await update.reply("❌ فایل بکاپ نامعتبر است یا خراب شده است.")
        except Exception as e:
            await update.reply(f"⚠️ خطا در بازخوانی فایل بکاپ: {str(e)}")
        finally:
            if os.path.exists(file_inline.file_name):
                os.remove(file_inline.file_name)

#set_owner
@bot.on_message_updates(filters.commands("سازنده", prefixes=""), filters.is_private)
async def set_creator(update: Updates):
    if not "admin_guid" in data or not data["admin_guid"].startswith("u0"):
        data["admin_guid"] = update.author_guid
        save_data(data)
        await update.reply("✅ 〔 شما به عنوان سازنده ربات تنظیم شدید! 〕")
    else:
        await update.reply("❗️ سازنده قبلاً تنظیم شده است.")

#learning_bot
@bot.on_message_updates(filters.commands("یادبگیر", prefixes=""), filters.is_group)
async def learn_phrase(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    learning_data = get_learning_data(update.object_guid)
    if not learning_data["enabled"]:
        await update.reply("❗️ - فیلتر یادگیری غیرفعال است و نمی‌توانید عبارتی یاد بگیرید.", auto_delete=timer_delete)
        return
    try:
        text = update.text.split("یادبگیر", 1)[1].strip()
        key, response = text.split(" ", 1)
    except ValueError:
        await update.reply(
            "❗️ - لطفاً عبارت را به شکل زیر وارد کنید:\n"
            "「یادبگیر کلید پاسخ」",
            auto_delete=timer_delete,
        )
        return
    if key in learning_data["phrases"]:
        await update.reply(
            f"❗️ - کلید 「{key}」 قبلاً یاد گرفته شده است!", auto_delete=timer_delete
        )
        return
    learning_data["phrases"][key] = response
    save_learning_data(update.object_guid, learning_data)
    await update.reply(
        f"✅ - کلید 「{key}」 با پاسخ 「{response}」 با موفقیت یاد گرفته شد!",
        auto_delete=timer_delete,
    )

#search_learning
@bot.on_message_updates(filters.commands("سرچ یادگیری", prefixes=""), filters.is_group)
async def search_learning(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    learning_data = get_learning_data(update.object_guid)
    if not learning_data["enabled"]:
        await update.reply("❗️ - فیلتر یادگیری غیرفعال است و نمی‌توانید جستجو کنید.", auto_delete=timer_delete)
        return
    try:
        query = update.text.split("سرچ یادگیری", 1)[1].strip()
    except IndexError:
        await update.reply("❗️ - لطفاً عبارت موردنظر برای جستجو را وارد کنید.", auto_delete=timer_delete)
        return
    results = {k: v for k, v in learning_data["phrases"].items() if query in k}
    if not results:
        await update.reply(f"❗️ - هیچ کلیدی با 「{query}」 یافت نشد.", auto_delete=timer_delete)
        return
    response = "\n".join([f"🔑 「{phrase}」 ┇ ✉️ 「{answer}」" for phrase, answer in results.items()])
    await update.reply(f"📜 〚 نتایج جستجو 〛\n\n{response}", auto_delete=timer_delete)

#send_learning
@bot.on_message_updates(filters.is_group)
async def respond_to_learning(update: Updates):
    group_data = get_group_data(update.object_guid)
    learning_data = get_learning_data(update.object_guid)
    if not learning_data["enabled"]:
        return
    for key, response in learning_data["phrases"].items():
        if re.search(re.escape(key), update.text, re.IGNORECASE):
            await update.reply(response)
            break

#learning_list
@bot.on_message_updates(filters.commands("لیست یادگیری", prefixes=""), filters.is_group)
async def list_learning(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    learning_data = get_learning_data(update.object_guid)
    if not learning_data["enabled"]:
        await update.reply("❗️ - فیلتر یادگیری غیرفعال است و نمی‌توانید لیست را مشاهده کنید.", auto_delete=timer_delete)
        return
    if not learning_data["phrases"]:
        await update.reply("❗️ - لیست یادگیری خالی است.", auto_delete=timer_delete)
        return
    response = "\n".join([f"🔑 「{phrase}」 ┇ ✉️ 「{response}」" for phrase, response in learning_data["phrases"].items()])
    await update.reply(f"📜 〚 لیست یادگیری 〛\n\n{response}", auto_delete=timer_delete)

#clear_learning
@bot.on_message_updates(filters.commands("پاکسازی یادگیری", prefixes=""), filters.is_group)
async def clear_learning(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    timer_delete = group_data["timer_delete"]
	    learning_data = get_learning_data(update.object_guid)
	    if not learning_data["enabled"]:
	        await update.reply("❗️ - فیلتر یادگیری غیرفعال است و نمی‌توانید لیست را پاکسازی کنید.", auto_delete=timer_delete)
	        return
	    if not learning_data["phrases"]:
	        await update.reply("❗️ - لیست یادگیری خالی است و نیازی به پاکسازی نیست.", auto_delete=timer_delete)
	        return
	    learning_data["phrases"] = {}
	    save_learning_data(update.object_guid, learning_data)
	    await update.reply("✅ - لیست یادگیری با موفقیت پاکسازی شد.", auto_delete=timer_delete)

#remove_learning
@bot.on_message_updates(filters.commands("حذف یادگیری", prefixes=""), filters.is_group)
async def delete_learning(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    timer_delete = group_data["timer_delete"]
	    learning_data = get_learning_data(update.object_guid)
	    if not learning_data["enabled"]:
	        await update.reply("❗️ - فیلتر یادگیری غیرفعال است و نمی‌توانید عبارتی حذف کنید.", auto_delete=timer_delete)
	        return
	    try:
	        key = update.text.split("حذف یادگیری", 1)[1].strip()
	    except IndexError:
	        await update.reply("❗️ - لطفاً عبارت موردنظر برای حذف را وارد کنید.", auto_delete=timer_delete)
	        return
	    if key not in learning_data["phrases"]:
	        await update.reply(f"❗️ - کلید 「{key}」 در لیست یادگیری وجود ندارد.", auto_delete=timer_delete)
	        return
	    del learning_data["phrases"][key]
	    save_learning_data(update.object_guid, learning_data)
	    await update.reply(f"✅ - کلید 「{key}」 با موفقیت از لیست یادگیری حذف شد.", auto_delete=timer_delete)

#top_users
@bot.on_message_updates(filters.is_group)
async def track_activity(update: Updates):
    increment_user_messages(update.object_guid, update.author_guid)

#top_users
@bot.on_message_updates(filters.commands("لیست فعال ها", prefixes=""), filters.is_group)
async def show_active_members(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    if "activity" not in group_data or not group_data["activity"]:
        await update.reply("❗️ 〔📭〕 هیچ فعالیتی ثبت نشده است!", auto_delete=timer_delete)
    else:
        sorted_activity = sorted(group_data["activity"].items(), key=lambda x: x[1], reverse=True)
        top_users = []
        for user_guid, count in sorted_activity[:10]:
            try:
                user = await bot.get_info(user_guid)
                if user.user.first_name:
                    name = f"نام: {user.user.first_name}"
                elif user.user.last_name:
                    name = f"نام خانوادگی: {user.user.last_name}"
                elif user.user.username:
                    name = f"یوزرنیم: @{user.user.username}"
                else:
                    name = "〔❓ ناشناس〕"
                top_users.append(f"🔹 〔{name}〕 ┇ 〔پیام‌ها: {count}〕")
            except Exception:
                top_users.append(f"🔸 〔نامشخص〕 ┇ 〔پیام‌ها: {count}〕")
        response = (
            "✨ 〚📊 لیست 10 کاربر فعال〛\n\n"
            + "\n".join(top_users) +
            "\n\n🌟 این کاربران بیشترین مشارکت را داشته‌اند!"
        )
        await update.reply(response, auto_delete=timer_delete)

#persian_date
def get_persian_date(dt):
    if not dt:
        return "زمان نامشخص"
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt)
        except ValueError:
            raise ValueError("زمان وارد شده معتبر نیست. از فرمت ISO استفاده کنید.")
    return jdatetime.datetime.fromgregorian(datetime=dt).strftime("%A %d %B %Y ساعت %H:%M")

#daily_active
@bot.on_message_updates(filters.commands("آمار روزانه", prefixes=""), filters.is_group)
async def daily_statistics(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data.get("timer_delete", 30)
    if "daily_stats" not in group_data:
        await update.reply("❗️ 〔📭〕 هنوز آماری جمع‌آوری نشده است!", auto_delete=timer_delete)
        return
    daily_stats = group_data["daily_stats"]
    start_time = group_data.get("stats_start_time")
    end_time = datetime.now()
    try:
        start_persian = get_persian_date(start_time) if start_time else "نامشخص"
        end_persian = get_persian_date(end_time)
    except ValueError as e:
        await update.reply(f"⚠️ خطا در پردازش تاریخ: {str(e)}", auto_delete=timer_delete)
        return
    user_activity_sorted = sorted(
        daily_stats["user_activity"].items(), key=lambda x: x[1], reverse=True
    )
    top_users = []
    for i, (user_guid, message_count) in enumerate(user_activity_sorted[:20]):
        try:
            user_info = await bot.get_info(user_guid)
            if user_info.user.first_name:
                name = user_info.user.first_name
            elif user_info.user.last_name:
                name = user_info.user.last_name
            elif user_info.user.username:
                name = f"@{user_info.user.username}"
            else:
                name = "〔❔ ناشناس〕"
            top_users.append(f"⪢ 〔رتبه {i + 1}〕 •〔{name}〕 پیام‌ها: 〔{message_count}〕")
        except Exception:
            top_users.append(f"⪢ 〔رتبه {i + 1}〕 •〔نامشخص〕 پیام‌ها: 〔{message_count}〕")
    response = (
        f"✨ 〚📊 آمار روزانه گروه〛\n"
        f"🗓 از {start_persian} تا {end_persian}\n\n"
        f"➤ 📨 کل پیام‌ها: 〔{daily_stats['total_messages']}〕\n"
        f"➤ 🎞️ کل گیف‌ها: 〔{daily_stats['total_gifs']}〕\n"
        f"➤ 🎬 کل ویدیوها: 〔{daily_stats['total_videos']}〕\n"
        f"➤ 🖼️ کل عکس‌ها: 〔{daily_stats['total_photos']}〕\n\n"
        f"⧼ 🏅 20 کاربر برتر: ⧽\n"
        + "\n".join(top_users)
    )
    await update.reply(response, auto_delete=timer_delete)

#user_active
@bot.on_message_updates(filters.commands("آمار", prefixes=""), filters.is_group)
async def show_user_stats(update: Updates):
    if update.text == "آمار":
	    group_data = get_group_data(update.object_guid)
	    timer_delete = group_data.get("timer_delete", 30)
	    if "activity" not in group_data or not group_data["activity"]:
	        await update.reply("❗️ 〔📭〕 هنوز هیچ فعالیتی ثبت نشده است!", auto_delete=timer_delete)
	        return
	    user_guid = update.author_guid
	    user_activity = group_data["activity"].get(user_guid, 0)
	    user_warnings = group_data["warnings"].get(user_guid, 0)
	    sorted_activity = sorted(group_data["activity"].items(), key=lambda x: x[1], reverse=True)
	    user_rank = next((i + 1 for i, (guid, _) in enumerate(sorted_activity) if guid == user_guid), "نامشخص")
	    try:
	        user = await bot.get_info(user_guid)
	        first_name = user.user.first_name or "نامشخص"
	        last_name = user.user.last_name or "نامشخص"
	        username = f"@{user.user.username}" if user.user.username else "نامشخص"
	        biography = user.user.bio or "وجود ندارد"
	    except Exception:
	        await update.reply("❗️ 〔👤〕 مشکلی در دریافت اطلاعات شما رخ داد.", auto_delete=timer_delete)
	        return
	    response = (
	        f"📊 〕- آمار فعالیت شما:\n\n"
	        f"👤 〕- نام: 「{first_name}」\n"
	        f"👥 〕- نام خانوادگی: 「{last_name}」\n"
	        f"📛 〕- یوزرنیم: 「{username}」\n"
	        f"🆔 〕- گوید: 「{user_guid}」\n"
	        f"📜 〕- بیوگرافی: 「{biography}」\n\n"
	        f"📨 〕- پیام‌های ارسالی: 「{user_activity} پیام」\n"
	        f"🏅 〕- رتبه شما در گروه: 「رتبه {user_rank}」\n"
	        f"⚠️ 〕- تعداد اخطارها: 「{user_warnings} اخطار」\n\n"
	        f"🌟 〕- با فعالیت بیشتر، رتبه خود را ارتقا دهید！"
	    )
	    await update.reply(response, auto_delete=timer_delete)

#user_reply_active
@bot.on_message_updates(filters.commands("آمارش", prefixes=""), filters.is_group)
async def show_other_user_stats(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data.get("timer_delete", 30)
    if "activity" not in group_data or not group_data["activity"]:
        await update.reply("❗️ 〔📭〕 هنوز هیچ فعالیتی ثبت نشده است!", auto_delete=timer_delete)
        return
    if update.reply_message_id:
        try:
            msg = await bot.get_messages_by_id(object_guid=update.object_guid, message_ids=[update.reply_message_id])
            user_guid = msg.messages[0].author_object_guid
        except Exception:
            await update.reply("❗️ 〔📭〕 نمی‌توانیم اطلاعات پیام ریپلای‌شده را دریافت کنیم!", auto_delete=timer_delete)
            return
    else:
        user_guid = update.author_guid
    user_activity = group_data["activity"].get(user_guid, 0)
    user_warnings = group_data["warnings"].get(user_guid, 0)
    sorted_activity = sorted(group_data["activity"].items(), key=lambda x: x[1], reverse=True)
    user_rank = next((i + 1 for i, (guid, _) in enumerate(sorted_activity) if guid == user_guid), "نامشخص")
    try:
        user = await bot.get_info(user_guid)
        first_name = user.user.first_name or "نامشخص"
        last_name = user.user.last_name or "نامشخص"
        username = f"@{user.user.username}" if user.user.username else "نامشخص"
        biography = user.user.bio or "وجود ندارد"
    except Exception:
        await update.reply(f"❗️ 〔👤〕 کاربر با شناسه 「{user_guid}」 یافت نشد!", auto_delete=timer_delete)
        return
    response = (
        f"📊 〕- آمار فعالیت کاربر:\n\n"
        f"👤 〕- نام: 「{first_name}」\n"
        f"👥 〕- نام خانوادگی: 「{last_name}」\n"
        f"📛 〕- یوزرنیم: 「{username}」\n"
        f"🆔 〕- گوید: 「{user_guid}」\n"
        f"📜 〕- بیوگرافی: 「{biography}」\n\n"
        f"📨 〕- پیام‌های ارسالی: 「{user_activity} پیام」\n"
        f"🏅 〕- رتبه در گروه: 「رتبه {user_rank}」\n"
        f"⚠️ 〕- تعداد اخطارها: 「{user_warnings} اخطار」\n\n"
        f"🌟 〕- با فعالیت بیشتر، رتبه خود را ارتقا دهید！"
    )
    await update.reply(response, auto_delete=timer_delete)

#sav_daily_report
@bot.on_message_updates(filters.is_group)
async def track_daily_activity(update: Updates):
    group_data = get_group_data(update.object_guid)
    if "daily_stats" not in group_data:
        group_data["daily_stats"] = {
            "total_messages": 0,
            "total_gifs": 0,
            "total_videos": 0,
            "total_photos": 0,
            "user_activity": {}
        }
        group_data["stats_start_time"] = datetime.now().isoformat()
    daily_stats = group_data["daily_stats"]
    daily_stats["total_messages"] += 1
    if hasattr(update, "gif") and update.gif:
        daily_stats["total_gifs"] += 1
    if hasattr(update, "video") and update.video:
        daily_stats["total_videos"] += 1
    if hasattr(update, "photo") and update.photo:
        daily_stats["total_photos"] += 1
    user_guid = update.author_guid
    if user_guid not in daily_stats["user_activity"]:
        daily_stats["user_activity"][user_guid] = 0
    daily_stats["user_activity"][user_guid] += 1
    save_data(data)

#add_group
@bot.on_message_updates(filters.commands(["/start","start","help","/help","شروع","راهنما"],prefixes=""),filters.is_private)
async def start_command(update: Updates):
	message = await update.reply(
		"""
👤 سلام به مدیریت「ربات روبیکا」خوش آمدی!

🛠️ برای افزودن 〔ربات〕 به گروه باید لینک گروه خود را ارسال کنید به صورت زیر :

🗨 جوین group_link 〔جای group_link لینک گروه خود را وارد کنید〕

💬 نکته : ربات به گروه های کمتر از 50 ممبر افزوده نمیشود!
		"""
	)
	text = """
👤 سلام به مدیریت「****」خوش آمدی!

🛠️ برای افزودن 〔**ربات**〕 به گروه باید لینک گروه خود را ارسال کنید به صورت زیر :

`جوین group_link` 〔جای group_link لینک گروه خود را وارد کنید〕

💬 نکته : ربات به گروه های کمتر از 50 ممبر افزوده نمیشود!

🖥 ارتباط با سازنده :


پیوی : 
🔗 | @Mngvfvjdsc"""
	await update.edit(text=text,message_id=message.message_id)

#join_group
@bot.on_message_updates(filters.commands("جوین", prefixes=""), filters.is_private)
async def join_group(update: Updates):
    try:
        if "pending_joins" not in data:
            data["pending_joins"] = []
        link_group = update.text.split("جوین")[1].strip()
        user_guid = update.author_guid
        if user_guid == data["admin_guid"]:
            try:
                group_info = await bot.join_chat(link_group)
                group_guid = group_info.group.group_guid
                title_group = group_info.group.group_title
                count_members = group_info.group.count_members
                if "joined_groups" not in data:
                    data["joined_groups"] = []
                if group_guid in data["joined_groups"]:
                    await update.reply(f"🤖 ربات قبلاً به گروه 「{title_group}」 اضافه شده است.")
                    return
                if int(count_members) >= 50:
                    data["joined_groups"].append(group_guid)
                    save_data(data)
                    await update.reply(f"✅ ربات در گروه 「{title_group}」 با موفقیت فعال شد.")
                    await bot.send_message(
                        object_guid=group_guid,
                        text=f"""
🤖 ربات 〔برنامه نویسان نوین〕 با موفقیت فعال شد!

❗️ لطفاً برای شروع فعالیت، ربات را به عنوان مدیر تنظیم کنید.
💬 برای مشاهده دستورات از (راهنما) استفاده کنید.

➕ نام گروه: 「{title_group}」
👤 تعداد کاربران: 「{count_members}」
                        """
                    )
                else:
                    await update.reply("❌ تعداد اعضای گروه کمتر از ۵۰ نفر است. ربات نمی‌تواند وارد شود!")
                    await bot.send_message(
			                object_guid=group_guid,
			                text="""〔🔻〕تعداد کاربران کمتر از 50 است!
			〔💬〕اکنون ربات گروه را ترک می‌کند."""
			            )
                    await bot.leave_group(group_guid=group_guid)
            except:
                await update.reply("🚫 خطا! لطفاً لینک صحیح وارد کنید.")
            return
        msg = await bot.send_message(
            object_guid=data["admin_guid"],
            text="|"
        )
        data["pending_joins"].append({
            "link": link_group,
            "user_guid": user_guid,
            "message_id": msg["message_update"]["message_id"]
        })
        save_data(data)
        await bot.edit_message(
            object_guid=data["admin_guid"],
            text=f"""
〔📤〕 درخواست جدید.
〔➕〕 عضویت ربات در گروه زیر:
🔗 لینک: 「{link_group}」
👤 درخواست‌دهنده: 「{user_guid}」
            """,           message_id=msg["message_update"]["message_id"]
        )
        await update.reply("📥 درخواست شما ذخیره شد و برای تأیید به سازنده ارسال گردید.")
    except Exception as e:
        await update.reply(f"⚠️ خطا: {str(e)}")

@bot.on_message_updates(filters.commands("لیست انتظار", prefixes=""), filters.is_private)
async def pending_requests(update: Updates):
    if update.author_guid != data.get("admin_guid"):
        return
    if "pending_joins" not in data or not data["pending_joins"]:
        await update.reply("❗️ لیست انتظار خالی است.")
        return

    response = "📋 لیست درخواست‌های معلق:\n\n"
    for index, request in enumerate(data["pending_joins"], 1):
        response += (
            f"🔢 {index}:\n"
            f"🔗 لینک: {request['link']}\n"
            f"👤 درخواست‌دهنده: {request['user_guid']}\n\n"
        )
    msg = await bot.send_message(update.object_guid,"|",update.message_id)
    await bot.edit_message(object_guid=update.object_guid,text=response,message_id=msg["message_update"]["message_id"])

@bot.on_message_updates(filters.commands("تایید", prefixes=""), filters.is_private)
async def approve_requests(update: Updates):
    if update.author_guid != data.get("admin_guid"):
        return
    try:
        if "pending_joins" not in data or not data["pending_joins"]:
            await update.reply("❗️ لیست درخواست‌های معلق خالی است!")
            return
        numbers = update.text.split("تایید")[1].strip().split()
        if not numbers:
            await update.reply("❗️ لطفاً شماره درخواست‌هایی که می‌خواهید تایید کنید را وارد کنید.")
            return
        success = []
        failed = []
        for number in numbers:
            try:
                index = int(number) - 1
                request = data["pending_joins"][index]
                group_info = await bot.join_chat(request["link"])
                group_guid = group_info.group.group_guid
                title_group = group_info.group.group_title
                count_members = group_info.group.count_members
                if int(count_members) < 50:
                    failed.append(number)
                    await bot.send_message(
                        object_guid=group_guid,
                        text="""〔🔻〕تعداد کاربران کمتر از 50 است!
〔💬〕اکنون ربات گروه را ترک می‌کند."""
                    )
                    await bot.leave_group(group_guid=group_guid)
                    continue
                if "joined_groups" not in data:
                    data["joined_groups"] = []
                data["joined_groups"].append(group_guid)
                success.append(number)
                msg = await bot.send_message(
                    object_guid=request["user_guid"],
                    text="|"
                )
                await bot.edit_message(
                    object_guid=request["user_guid"],
                    text=f"✅ درخواست شما تایید شد و ربات به گروه 「{title_group}」 افزوده شد!",
                    message_id=msg["message_update"]["message_id"]
                )
                await bot.send_message(
                    object_guid=group_guid,
                    text=f"""
🤖 ربات 〔برنامه نویسان〕 با تایید ادمین فعال شد!

❗️ لطفاً ربات را به عنوان مدیر گروه تنظیم کنید.
💬 برای مشاهده دستورات از (راهنما) استفاده کنید.

➕ نام گروه: 「{title_group}」
👤 تعداد کاربران: 「{count_members}」
                    """
                )
                data["pending_joins"].pop(index)
            except Exception as e:
                failed.append(number)
        save_data(data)
        response = "✅ نتایج عملیات تایید:\n\n"
        if success:
            response += "🎉 درخواست‌های تاییدشده:\n" + "، ".join(success) + "\n\n"
        if failed:
            response += "❌ درخواست‌های ناموفق:\n" + "، ".join(failed)
        msg = await bot.send_message(update.object_guid,"|",update.message_id)
        await bot.edit_message(object_guid=update.object_guid,text=response,message_id=msg["message_update"]["message_id"])
    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {str(e)}")

@bot.on_message_updates(filters.commands("رد درخواست", prefixes=""), filters.is_private)
async def reject_requests(update: Updates):
    if update.author_guid != data.get("admin_guid"):
        return
    try:
        if "pending_joins" not in data or not data["pending_joins"]:
            await update.reply("❗️ لیست درخواست‌های معلق خالی است!")
            return
        numbers = update.text.split("رد درخواست")[1].strip().split()
        if not numbers:
            await update.reply("❗️ لطفاً شماره درخواست‌هایی که می‌خواهید رد کنید را وارد کنید.")
            return
        success = []
        failed = []
        for number in numbers:
            try:
                index = int(number) - 1
                request = data["pending_joins"].pop(index)
                success.append(number)
                msg = await bot.send_message(
                    object_guid=request["user_guid"],
                    text="|"
                )
                await bot.edit_message(
                    object_guid=request["user_guid"],
                    text=f"❌ درخواست شما برای گروه با لینک 「{request['link']}」 رد شد.",
                    message_id=msg["message_update"]["message_id"]
                )
            except Exception as e:
                failed.append(number)
        save_data(data)
        response = "❌ نتایج رد درخواست‌ها:\n\n"
        if success:
            response += "🚫 درخواست‌های ردشده:\n" + "، ".join(success) + "\n\n"
        if failed:
            response += "⚠️ درخواست‌های ناموفق:\n" + "، ".join(failed)
        await update.reply(response)

    except Exception as e:
        await update.reply(f"⚠️ خطایی رخ داد: {str(e)}")

#help_command
@bot.on_message_updates(filters.commands("راهنما", prefixes=""),filters.is_group)
async def help_command(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    help_message = (
"""💬〕راهنمای دستورات مدیریت〔〕:

🗨〕「 🛠️ راهنمای دستورات ربات 🛠️ 🖥 راهنما سازنده: 🔸 پاکسازی گروه ها - پاکسازی گروه های کم فعالیت〔🧹〕 🔸 ارسال همگانی - ارسال پیام همگانی〔💬〕 👋🏽 تنظیم خوشامدگویی و خداحافظی: 🔹 تنظیم خوشامدگویی - ریپلای روی متن〔🗨〕 🔹 تنظیم خداحافظی - ریپلای روی متن〔🗨〕 🔧 تنظیم قوانین گروه: 🔸 ثبت قوانین - ریپلای روی متن〔💬〕 🔸 قوانین - دیدن قوانین گروه〔📖〕 💬 دیدن مقدار گروه ها: 🔸 گروه ها - دیدن لیست گروه ها〔🗒〕 🎶 پخش موزیک در کال: 🔹 پخش اسم اهنگ - اسم اهنگ را جلوی دستور پخش بگذارید یا ریپلای کنید روی موزیک〔🤖〕 🔹 ولوم 50 - جای 50 ولوم مورد نظر قبل از پخش موسیقی 〔🤖〕 🔹 قطع - قطع موزیک〔🤖〕 💬 حذف پیام ها: 🔸 پاکسازی گروه - پاکسازی کلی پیام های گروه〔🧹〕 🔸 حذف پیام 5 - جای 5 مقدار موردنظر〔🧹〕 🖥 راهنمای سازنده: 🔹 مالک - مالک کردن کاربران〔👤〕 🔹 حذف مالک - حدف کردن مالکیت کاربر〔🔻〕 🔹 پاکسازی مالک - پاکسازی لیست مالک〔🧹〕 🔹 لیست مالک - نمایش لیست مالک های گروه〔🗒〕 🔹 ویژه - ویژه کردن کاربران〔👤〕 🔹 حذف ویژه - حذف کردن ویژگیت کاربر〔🔻〕 🔹 پاکسازی ویژه - پاکسازی لیست ویژه〔🧹〕 🔹 لیست ویژه - نمایش لیست ویژه های گروه〔🗒〕 👮 مدیریت مسدودیت کاربران: 🔸 بن - مسدود کردن کاربر 〔🚫〕 🔸 انبن - آزاد کردن کاربر 〔✅〕 🟢 مدیریت معافیت کاربران: 🔹 معاف - افزودن کاربر به لیست معاف 〔🟢〕 🔹 حذف معاف - حذف کاربر از لیست معاف 〔✖️〕 🔹 لیست معاف - نمایش لیست کاربران معاف 〔📋〕 🔹 پاکسازی معاف - حذف همه کاربران از لیست معاف 〔🧹〕 ⚙️ تنظیمات فیلترها: 🔸 افزودن فیلتر 「کلمات」 - اضافه کردن کلمات به فیلتر 〔🔐〕 🔸 حذف فیلتر 「کلمات」 - حذف کلمات از فیلتر 〔🔓〕 🔸 لیست فیلترها - نمایش تمام کلمات فیلترشده 〔📄〕 🔸 تغییر وضعیت 「نام فیلتر」 - روشن/خاموش کردن فیلتر 〔🔁〕 🔸 وضعیت فیلترها - نمایش وضعیت تمامی فیلترها 〔🔍〕 ⚠️ مدیریت هشدارها: 🔹 اخطار - صدور هشدار به کاربر 〔⚠️〕 🔹 حذف اخطار - حذف تمام هشدارهای کاربر 〔🚫〕 🔹 لیست اخطار - نمایش لیست کاربران دارای هشدار 〔📋〕 🔹 پاکسازی اخطار - حذف تمام هشدارها 〔🧹〕 🔹 تنظیم حد اخطار 「عدد」 - تنظیم تعداد اخطارها برای مسدودیت 〔🔢〕 🔇 مدیریت سکوت: 🔸 سکوت - افزودن کاربر به لیست سکوت 〔🔇〕 🔸 حذف سکوت - حذف کاربر از لیست سکوت 〔🔊〕 🔸 لیست سکوت - نمایش لیست کاربران در سکوت 〔📄〕 🔸 پاکسازی سکوت - حذف همه کاربران از سکوت 〔🧹〕 📛 مدیریت کیل (ممنوعیت): 🔹 کیل - افزودن کاربر به لیست ممنوعیت 〔🚫〕 🔹 حذف کیل - حذف کاربر از لیست ممنوعیت 〔❌〕 🔹 لیست کیل - نمایش لیست ممنوعیت 〔📋〕 🔹 پاکسازی کیل - پاک کردن لیست ممنوعیت 〔🧹〕 🈺️ آمار ها: 🔸 آمار - نمایش آمار شما〔💬〕 🔸 آمارش - نمایش آمار شخص〔🗒〕 🔸 آمار روزانه - نمایش آمار روزانه گروه〔🗨〕 🔸 لیست فعال ها - نمایش 10 کاربر فعال گروه〔➕️〕 📚 مدیریت یادگیری: 🔹 یادبگیر 「کلید پاسخ」 - آموزش کلید و پاسخ به ربات 〔📘〕 🔹 حذف یادگیری 「کلید」 - حذف یک کلید و پاسخ آن از لیست یادگیری 〔🗑️〕 🔹 لیست یادگیری - نمایش تمام کلیدها و پاسخ‌های یاد گرفته شده 〔📋〕 🔹 سرچ یادگیری 「عبارت」 - جستجو در میان کلیدها 〔🔍〕 🔹 پاکسازی یادگیری - حذف تمام کلیدها و پاسخ‌ها از لیست یادگیری 〔🧹〕 ⏱️ تنظیمات زمانی: 🔸 تایمر حذف 「عدد」 - تنظیم زمان حذف پیام‌ها 〔⏲️〕 🔹 افزودن به گروه: 🔗 جوین https://... ❗️پیوی ارسال کنید مانند دستور بالا جلوی 〔🔗〕دستور لینک گروه خود را قرار دهید اوقات شرعی (شهر) به جای شهر .، شهر مورد نظر را وارد کنید🏢 بکاپ گیری♨️ اجرای بکاپ⛺ تنظیم حد اخطار 100(به جای 100عدد مورد نظر رو وارد کنید برای دریافت اخطار و بن کردن کاربران⛔ قفل فیلترها{[قفل کردن کلیه ویژگی های ربات]}✅ بازکردن فیلترها   #باز_کردن_کلیه_قابلیت_ربات نظرسنجی ^ ایجاد نظر سنجی بین کاربرای ^ اوقات شرعی ارومیه |به جای ارومیه شهر مورد نظر رو تایپ کنید✅| 📢 سایر: 🔹 راهنما - نمایش این راهنما 〔📜〕 📌 نکته: دستورات را بدون پیشوند وارد کنید. 」"""
    )
    await update.reply(help_message, auto_delete=timer_delete)

#warn_add
@bot.on_message_updates(filters.commands("اخطار", prefixes=""), filters.is_group)
async def warn_user(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        warnings_data = group_data.setdefault("warnings", {})
        guids = await extract_guid_list(update, "اخطار", timer_delete)
        if not guids:
            return
        warn_limit = group_data.get("warn_limit", 3)
        response_messages = []  
        for guid in guids:
            try:
                if guid.startswith("@"):
                    info = await bot.get_info(username=guid[1:])
                    user_guid = info.user.user_guid
                elif guid.startswith("u0"):
                    user_guid = guid
                else:
                    response_messages.append(f"❗️ - شناسه نامعتبر: 「{guid}」")
                    continue
                warnings_data[user_guid] = warnings_data.get(user_guid, 0) + 1
                warn_count = warnings_data[user_guid]
                save_data(data)
                user_info = await bot.get_info(user_guid)
                name = get_user_display_name(user_info)

                response_messages.append(
                    f"⚠️ - به کاربر 「{name}」 اخطار داده شد!\n"
                    f"📊 تعداد اخطارها: 「{warn_count} اخطار」"
                )
                if warn_count == warn_limit:
                    try:
                        await bot.ban_group_member(update.object_guid, user_guid)
                        response_messages.append(
                            f"🚫 - کاربر 「{name}」 به دلیل رسیدن به حد اخطار ({warn_limit}) مسدود شد."
                        )
                    except Exception as e:
                        response_messages.append(
                            f"❗️ - خطا در مسدود کردن کاربر 「{name}」: {str(e)}"
                        )
            except Exception as e:
                response_messages.append(
                    f"❗️ - خطا در پردازش کاربر: 「{guid}」\n⚠️ خطا: {str(e)}"
                )
        await update.reply("\n".join(response_messages), auto_delete=timer_delete)

#warn_limit
@bot.on_message_updates(filters.commands("تنظیم حد اخطار", prefixes=""),filters.is_group)
async def set_warn_limit_command(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    timer_delete = group_data["timer_delete"]
	    try:
	        warn_limit = int(update.text.split("تنظیم حد اخطار")[1].strip())
	        if warn_limit < 1 or warn_limit > 100:
	            await update.reply(
	                "❗️ - مقدار باید بین 〔1 تا 100〕 باشد.\n⚠️ لطفاً یک مقدار صحیح وارد کنید.", 
	                auto_delete=timer_delete
	            )
	            return
	        group_data["warn_limit"] = warn_limit
	        save_data(data)
	        await update.reply(
	            f"⚙️ - حد اخطار جدید تنظیم شد: 〔🔢 {warn_limit}〕\n"
	            f"⚠️ کاربران پس از رسیدن به این تعداد اخطار، مسدود خواهند شد.",
	            auto_delete=timer_delete
	        )
	    except (ValueError, IndexError):
	        await update.reply(
	            "❗️ - دستور اشتباه است. لطفاً مقدار عددی به صورت زیر وارد کنید:\n"
	            "📝 مثال: تنظیم حد اخطار 5", 
	            auto_delete=timer_delete
	        )

#add_filter
async def add_filters(update, data, filters_to_add):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    added_filters = []
    duplicate_filters = []
    for filter_to_add in filters_to_add:
        if not filter_to_add:
            continue
        if filter_to_add in group_data["filter"]:
            duplicate_filters.append(filter_to_add)
        else:
            group_data["filter"].append(filter_to_add)
            added_filters.append(filter_to_add)
    save_data(data)
    response = ""
    if added_filters:
        formatted_filters = [f"• کلمه : 「{filter_to_add}」 〔🔐〕" for filter_to_add in added_filters]
        response += "• کلمات اضافه شده:\n" + "\n".join(formatted_filters) + "\n"
    if duplicate_filters:
        formatted_duplicate_filters = [f"• کلمه : 〔{filter_to_add}〕 〔❌〕" for filter_to_add in duplicate_filters]
        response += "• کلمات وجود داشته:\n" + "\n".join(formatted_duplicate_filters)
    await update.reply(response.strip(), auto_delete=timer_delete)

#add_filter
@bot.on_message_updates(filters.commands("افزودن فیلتر", prefixes=""),filters.is_group)
async def add_filter_command(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    try:
	        filters_to_add = update.text.split("افزودن فیلتر")[1].strip().split()
	    except IndexError:
	        await update.reply("❗️ - لطفا کلمات فیلتر را وارد کنید.", auto_delete=5)
	        return
	    if not filters_to_add:
	        await update.reply("❗️ - لطفا یک یا چند کلمه مشخص کنید.", auto_delete=5)
	        return
	    await add_filters(update, data, filters_to_add)

#remove_filter
async def remove_filter(update, data, filters_to_remove):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    removed_filters = []
    not_found_filters = []
    for filt in filters_to_remove:
        if filt in group_data["filter"]:
            group_data["filter"].remove(filt)
            removed_filters.append(filt)
        else:
            not_found_filters.append(filt)
    save_data(data)
    response = ""
    if removed_filters:
        formatted_removed = [f"• کلمه : 「{filt}」 〔🔓〕" for filt in removed_filters]
        response += "• کلمات حذف شده:\n" + "\n".join(formatted_removed) + "\n"
    if not_found_filters:
        formatted_not_found = [f"• کلمه : 〔{filt}〕 〔❌〕" for filt in not_found_filters]
        response += "• کلمات یافت نشده:\n" + "\n".join(formatted_not_found)
    await update.reply(response.strip(), auto_delete=timer_delete)

#remove_filter
@bot.on_message_updates(filters.commands("حذف فیلتر", prefixes=""),filters.is_group)
async def remove_filter_command(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    try:
	        filters_to_remove = update.text.split("حذف فیلتر")[1].strip().split()
	    except IndexError:
	        await update.reply("❗️ - لطفا کلمات فیلتر را برای حذف وارد کنید.", auto_delete=5)
	        return
	    if not filters_to_remove:
	        await update.reply("❗️ - لطفا یک یا چند کلمه مشخص کنید.", auto_delete=5)
	        return
	    await remove_filter(update, data, filters_to_remove)

#filter_list
async def list_filter_command(update: Updates, data):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]  
    if not group_data["filter"]:
        await update.reply("❗️ - هیچ فیلتر فعالی وجود ندارد.", auto_delete=timer_delete)
    else:
        formatted_filters = [
            f"• کلمه : 〔{format_filter_for_display(f)}〕「🔐」" for f in group_data["filter"]
        ]
        filters_list = "\n".join(formatted_filters)
        total_filters = len(group_data["filter"])
        response = (
            f"• لیست فیلترها\n"
            f"• تعداد فیلتر ها : 〔{total_filters}〕\n\n"
            f"{filters_list}"
        )
        await update.reply(response, auto_delete=timer_delete)

#filter_list
@bot.on_message_updates(filters.commands("لیست فیلترها", prefixes=""),filters.is_group)
async def list_filter_command_wrapper(update: Updates):
    await list_filter_command(update, data)

#remove_warn
@bot.on_message_updates(filters.commands("حذف اخطار", prefixes=""), filters.is_group)
async def remove_warning(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        guids = await extract_guid_list(update, "حذف اخطار", timer_delete)
        if not guids:
            await update.reply("❗️ - لطفاً ریپلای کنید یا GUID/یوزرنیم کاربر را وارد کنید.", auto_delete=timer_delete)
            return
        response_messages = []
        for guid in guids:
            try:
                if guid.startswith("@"):
                    info = await bot.get_info(username=guid[1:])
                else:
                    info = await bot.get_info(object_guid=guid)
                user_guid = info.user.user_guid
                name = get_user_display_name(info)
                if user_guid not in group_data["warnings"]:
                    response_messages.append(f"❗️ - کاربر 「{name}」 هیچ اخطاری ندارد.")
                else:
                    del group_data["warnings"][user_guid]
                    save_data(data)
                    response_messages.append(f"✅ - تمامی اخطارهای کاربر 「{name}」 حذف شدند.")
            except Exception as e:
                response_messages.append(f"⚠️ - خطا در پردازش کاربر با GUID 「{guid}」: {str(e)}")
        await update.reply("\n".join(response_messages), auto_delete=timer_delete)
        
#warning_user
async def handle_warning(update, user_guid, reason, data):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    if user_guid not in group_data["warnings"]:
        group_data["warnings"][user_guid] = 1
    else:
        group_data["warnings"][user_guid] += 1
    warning_count = group_data["warnings"][user_guid]
    warn_limit = group_data["warn_limit"]
    info = await bot.get_info(user_guid)
    if warning_count == warn_limit:
        await update.ban_member()
        await update.reply(f"🚫 کاربر [{get_user_display_name(info)}]({user_guid}) به علت دریافت بیش از حد اخطار از گروه اخراج شد.", auto_delete=timer_delete)
        del group_data["warnings"][user_guid]
    else:
        await update.reply(f"⚠️ - اخطار {warning_count}/{warn_limit} \n👤 - کاربر: [{get_user_display_name(info)}]({user_guid}) \n❗️ - دلیل: 「{reason}」", auto_delete=timer_delete)    
    save_data(data)

#filter_link
@bot.on_message_updates(filters.is_group)
async def filter_link(update: Updates):
    if re.search(r"(https?://|www\.|rubika\.ir|@|join[g|c])", update.text):
	    if False in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
		    group_data = get_group_data(update.object_guid)
		    if not update.author_guid in group_data["moaf"]:
			    timer_delete = group_data["timer_delete"]
			    filters_status = group_data["filters_status"]
			    if filters_status.get("link_filter", False):
			    	await update.delete()
			    	await handle_warning(update, update.author_guid,"لینک", data)

#filter_forward
@bot.on_message_updates(filters.is_forward,filters.is_group)
async def filter_forward(update: Updates):
    if False in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    if not update.author_guid in group_data["moaf"]:
		    timer_delete = group_data["timer_delete"]
		    filters_status = group_data["filters_status"]
		    if filters_status.get("forward_filter", False):
		    	await update.delete()
		    	await handle_warning(update, update.author_guid, "فوروارد", data)

#filter_word
@bot.on_message_updates(filters.is_group)
async def filter_word(update: Updates):
    if False in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    if not update.author_guid in group_data["moaf"]:
		    timer_delete = group_data["timer_delete"]
		    filters_status = group_data["filters_status"]
		    if filters_status.get("word_filter", False):
		        for filt in group_data["filter"]:
		            if re.search(re.escape(filt), update.text, re.IGNORECASE):
		                await update.delete()
		                await handle_warning(update, update.author_guid, f"کلمات فحاشی: {format_filter_for_display(filt)}", data)
		                break

#set_timer_delete
@bot.on_message_updates(filters.commands("تایمر حذف", prefixes=""), filters.is_group)
async def set_timer_command(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
        group_data = get_group_data(update.object_guid)
        try:
            timer_minutes = int(update.text.split("تایمر حذف")[1].strip())
            if timer_minutes < 1 or timer_minutes > 10:
                await update.reply("❗️ - مقدار باید بین 1 تا 10 دقیقه باشد.", auto_delete=5)
                return
            timer_seconds = timer_minutes * 60
            group_data["timer_delete"] = timer_seconds
            save_data(data)
            await update.reply(f"⏱️ - تایمر حذف پیام به {timer_minutes} دقیقه ({timer_seconds} ثانیه) تغییر یافت.", auto_delete=timer_seconds)
        except ValueError:
            await update.reply("❗️ - لطفا یک مقدار معتبر وارد کنید.", auto_delete=5)

#warn_list
@bot.on_message_updates(filters.commands("لیست اخطار", prefixes=""),filters.is_group)
async def list_warnings(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]    
    if not group_data["warnings"]:
        await update.reply("❗️ - لیست اخطار خالی است. 〔🚫〕", auto_delete=timer_delete)
    else:
        users = []
        for i, guid in enumerate(group_data["warnings"]):
            try:
                info = await bot.get_info(object_guid=guid)
                name = get_user_display_name(info)
                warning_count = group_data["warnings"].get(guid, 0)
                users.append(f"• {i + 1} - 「[{name}]({guid})」〔⚠️〕 تعداد اخطار: 〔{warning_count}〕")
            except Exception as e:
                users.append(f"• {i + 1} - 「[نامشخص]({guid})」〔❓〕")    
        await update.reply(f"⚠️ لیست اخطار:\n" + "\n".join(users), auto_delete=timer_delete)

#moaf_list
@bot.on_message_updates(filters.commands("لیست معاف", prefixes=""),filters.is_group)
async def list_moaf(update: Updates):
    test = await bot.get_messages_interval(object_guid=update.object_guid,middle_message_id=update.message_id)
    message_id = [i.message_id for i in test.messages]
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]    
    if not group_data["moaf"]:
        await update.reply("❗️ - لیست معاف خالی است. 〔🚫〕", auto_delete=timer_delete)
    else:
        users = []
        for i, guid in enumerate(group_data["moaf"]):
            try:
                info = await bot.get_info(object_guid=guid)
                name = get_user_display_name(info)
                users.append(f"• {i + 1} - 「[{name}]({guid})」〔🟢〕")
            except Exception as e:
                users.append(f"• {i + 1} - 「[نامشخص]({guid})」〔❓〕")        
        await update.reply(f"🟢 لیست معاف:\n" + "\n".join(users), auto_delete=timer_delete)

#delete_messages
@bot.on_message_updates(filters.commands("حذف پیام", prefixes=""), filters.is_group)
async def delete_messages_all(update: Updates):
    try:
        if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	        if update.reply_message_id:
	        	await bot.delete_messages(object_guid=update.object_guid,message_ids=[update.reply_message_id])
	        	await update.reply("💬 - پیام ریپلای شده با موفقیت حذف شد〔🧹〕")
	        number = int(update.text.split("حذف پیام")[1].strip())
	        total_deleted = 0
	        while total_deleted < number:
	            remaining = number - total_deleted
	            get_message = await bot.get_messages_interval(
	                object_guid=update.object_guid,
	                middle_message_id=update.message_id
	            )           
	            if not get_message.messages:
	                await update.reply(f"💬 - تنها [{total_deleted}[ پیام حذف شد، پیام بیشتری یافت نشد〔🧹〕")
	                return      
	            message_ids = [i.message_id for i in get_message.messages]
	            to_delete = message_ids[:remaining]
	            await bot.delete_messages(object_guid=update.object_guid, message_ids=to_delete)
	            total_deleted += len(to_delete)
	        await update.reply(f"💬 - [{total_deleted}] پیام با موفقیت حذف شد〔🧹〕")
    except Exception as e:
    	print(e)

#clear_group
@bot.on_message_updates(filters.commands("پاکسازی گروه", prefixes=""), filters.is_group)
async def clear_group(update: Updates):
    try:
        if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	        await update.reply("💬 - عملیات پاکسازی شروع شد〔🧹〕")
	        total_deleted = 0
	        while True:
	            get_message = await bot.get_messages_interval(
	                object_guid=update.object_guid,
	                middle_message_id=update.message_id
	            )   
	            if not get_message.messages:
	                break
	            message_ids = [i.message_id for i in get_message.messages]
	            await bot.delete_messages(object_guid=update.object_guid, message_ids=message_ids)
	            total_deleted += len(message_ids)
	        await update.reply(f"💬 - عملیات پاکسازی تمام شد تعداد {total_deleted} پیام حذف شد〔🧹〕")
    except Exception as e:
    	print(e)

#mute_list
@bot.on_message_updates(filters.commands("لیست سکوت", prefixes=""),filters.is_group)
async def list_mute(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]    
    if not group_data["mute"]:
        await update.reply("❗️ - لیست سکوت خالی است. 〔🚫〕", auto_delete=timer_delete)
    else:
        users = []
        for i, guid in enumerate(group_data["mute"]):
            try:
                info = await bot.get_info(object_guid=guid)
                name = get_user_display_name(info)
                users.append(f"• {i + 1} - 「[{name}]({guid})」〔🔇〕")
            except Exception as e:
                users.append(f"• {i + 1} - 「[نامشخص]({guid})」〔❓〕")        
        await update.reply(f"🔇 لیست سکوت:\n" + "\n".join(users), auto_delete=timer_delete)

#clear_mute
@bot.on_message_updates(filters.commands("پاکسازی سکوت", prefixes=""),filters.is_group)
async def clear_mute_list(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    timer_delete = group_data["timer_delete"]
	    if "mute" not in group_data or not group_data["mute"]:
	        await update.reply("❗️ - لیست سکوت خالی است. 〔🚫〕", auto_delete=timer_delete)
	    else:
	        mute_count = len(group_data["mute"])
	        group_data["mute"] = set()
	        save_data(data)
	        await update.reply(f"✅ - لیست سکوت پاکسازی شد. 〔🧹〕 ({mute_count} کاربر حذف شدند) 〔🙅‍♂️〕", auto_delete=timer_delete)
	
#clear_moaf
@bot.on_message_updates(filters.commands("پاکسازی معاف", prefixes=""),filters.is_group)
async def clear_moaf_list(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    timer_delete = group_data["timer_delete"]
	    if "moaf" not in group_data or not group_data["moaf"]:
	        await update.reply("❗️ - لیست معاف خالی است. 〔🚫〕", auto_delete=timer_delete)
	    else:
	        moaf_count = len(group_data["moaf"])
	        group_data["moaf"] = set()
	        save_data(data)
	        await update.reply(f"✅ - لیست معاف پاکسازی شد. 〔🧹〕 ({moaf_count} کاربر حذف شدند) 〔🙅‍♂️〕", auto_delete=timer_delete)

#set_ghanon
@bot.on_message_updates(filters.commands("ثبت قوانین", prefixes=""), filters.is_group)
async def set_rules(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        if update.reply_message_id:
            msg = await bot.get_messages_by_id(object_guid=update.object_guid, message_ids=[update.reply_message_id])
            rules_text = msg.messages[0].text
        else:
            try:
                rules_text = update.text.split("ثبت قوانین", 1)[1].strip()
            except IndexError:
                await update.reply("❗️ لطفاً روی پیام ریپلای کنید یا قوانین را بعد از دستور وارد کنید.", auto_delete=timer_delete)
                return
        if not rules_text:
            await update.reply("❗️ متن قوانین نمی‌تواند خالی باشد.", auto_delete=timer_delete)
            return
        group_data["rules"] = rules_text
        save_data(data)
        await update.reply("✅ قوانین با موفقیت ثبت شد.", auto_delete=timer_delete)
    else:
        await update.reply("❗️ شما اجازه‌ی ثبت قوانین را ندارید.", auto_delete=5)

#view_ghanon
@bot.on_message_updates(filters.commands(["قانون","قوانین"],prefixes=""), filters.is_group)
async def show_rules(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data.get("timer_delete", 30)
    rules_text = group_data.get("rules")
    if not rules_text:
        await update.reply("❗️ قوانین برای این گروه تنظیم نشده است.", auto_delete=timer_delete)
        return
    await update.reply(
        f"📜 〚 قوانین گروه 〛\n\n{rules_text}\n\n🔖 رعایت قوانین برای همه الزامی است.",
        auto_delete=timer_delete
    )
    
#ban
@bot.on_message_updates(filters.commands("بن",prefixes=""))
async def ban_command(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
    	if update.reply_message_id:
    		user = await bot.get_messages_by_id(object_guid=update.object_guid,message_ids=[update.reply_message_id])
    		user_guid = user.messages[0].author_object_guid
    	if "@" in update.text:
    		user = await bot.get_info(username=update.text.split("بن")[1].strip())
    		user_guid = user.user_guid
    	if "u0" in update.text:
    		user_guid = update.text.split("بن")[1].strip()
    	await update.ban_member(user_guid=user_guid)
    	await update.reply("👤 کاربر با موفقیت بن شد.")

#unabn
@bot.on_message_updates(filters.commands("انبن",prefixes=""))
async def unabn_command(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
    	if update.reply_message_id:
    		user = await bot.get_messages_by_id(object_guid=update.object_guid,message_ids=[update.reply_message_id])
    		user_guid = user.messages[0].author_object_guid
    	if "@" in update.text:
    		user = await bot.get_info(username=update.text.split("انبن")[1].strip())
    		user_guid = user.user_guid
    	if "u0" in update.text:
    		user_guid = update.text.split("انبن")[1].strip()
    	await update.unban_member(user_guid=user_guid)
    	await update.reply("👤 کاربر با موفقیت انبن شد.")

#exctract_guid
async def extract_multiple_guids(update, command, timer_delete):
    guids = []
    if update.reply_message_id:
        try:
            reply_msg = await bot.get_messages_by_id(update.object_guid, [update.reply_message_id])
            reply_guid = reply_msg.messages[0].author_object_guid
            guids.append(reply_guid)
        except Exception:
            pass
    if command in update.text:
        try:
            users = update.text.split(command, 1)[1].strip().split()
            for user in users:
                guids.append(user.strip("@"))
        except IndexError:
            pass
    if not guids:
        await update.reply("❗️ لطفاً از ریپلای، یوزرنیم یا GUID استفاده کنید.", auto_delete=timer_delete)
        return None
    return guids

@bot.on_message_updates(filters.is_group)
async def post_estory(update: Updates):
	get_type = await bot.get_messages_by_id(object_guid=update.object_guid,message_ids=[update.message_id])
	type = get_type["messages"][0]["type"]
	if type in ["RubinoPost","RubinoStory"]:
		await update.delete()

#clear_warn
@bot.on_message_updates(filters.commands("پاکسازی اخطار", prefixes=""),filters.is_group)
async def clear_warning_list(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    timer_delete = group_data["timer_delete"]
	    if "warnings" not in group_data or not group_data["warnings"]:
	        await update.reply("❗️ - لیست اخطار خالی است. 〔🚫〕", auto_delete=timer_delete)
	    else:
	        warnings_count = len(group_data["warnings"])
	        group_data["warnings"] = {}
	        save_data(data)
	        await update.reply(f"✅ - لیست اخطار پاکسازی شد. 〔🧹〕 ({warnings_count} کاربر حذف شدند) 〔🙅‍♂️〕", auto_delete=timer_delete)

#kill_list
@bot.on_message_updates(filters.commands("لیست کیل", prefixes=""),filters.is_group)
async def list_kill(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    if "kill" not in group_data or not group_data["kill"]:
        await update.reply("❗️ - لیست کیل خالی است. 〔🚫〕", auto_delete=timer_delete)
    else:
        users = []
        for i, guid in enumerate(group_data["kill"]):
            try:
                info = await bot.get_info(object_guid=guid)
                name = get_user_display_name(info)
                users.append(f"• {i + 1} - 「[{name}]({guid})」〔❌〕")
            except Exception as e:
                users.append(f"• {i + 1} - 「[نامشخص]({guid})」〔❓〕")   
        await update.reply(f"🔴 لیست کیل:\n" + "\n".join(users), auto_delete=timer_delete)

#clear_kill
@bot.on_message_updates(filters.commands("پاکسازی کیل", prefixes=""),filters.is_group)
async def clear_kill_list(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    timer_delete = group_data["timer_delete"]
	    if "kill" not in group_data or not group_data["kill"]:
	        await update.reply("❗️ - لیست کیل خالی است. 〔🚫〕", auto_delete=timer_delete)
	    else:
	        kill_count = len(group_data["kill"])
	        group_data["kill"] = set()
	        save_data(data)
	        await update.reply(f"✅ - لیست کیل پاکسازی شد. 〔🧹〕 ({kill_count} کاربر حذف شدند) 〔🙅‍♂️〕", auto_delete=timer_delete)

#kill_members
@bot.on_message_updates(filters.is_group)
async def handle_member_join(update: Updates):
    group_data = get_group_data(update.object_guid)
    if not group_data["filters_status"]["kill_system"]:
    	return
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data.get("timer_delete", 5)
    try:
        event_data = update.event_data
        event_type = event_data["type"]
        if event_type == "JoinedGroupByLink" or update.text:
            user_guid = event_data["performer_object"]["object_guid"]
            if "kill" in group_data and user_guid in group_data["kill"]:
                user_info = await bot.get_info(user_guid)
                username = get_user_display_name(user_info)
                await bot.ban_group_member(group_guid=update.object_guid, member_guid=user_guid)
                await update.reply(f"❌ کاربر [{username}]({user_guid}) به دلیل موجود بودن در لیست کیل از گروه حذف شد.", auto_delete=timer_delete)
        elif event_type == "AddedGroupMembers":
            added_members = event_data.get("peer_objects", [])
            for member in added_members:
                user_guid = member["object_guid"]
                if "kill" in group_data and user_guid in group_data["kill"]:
                    user_info = await bot.get_info(user_guid)
                    username = get_user_display_name(user_info)
                    await bot.ban_group_member(group_guid=update.object_guid, member_guid=user_guid)
                    await update.reply(f"❌ کاربر [{username}]({user_guid}) به دلیل موجود بودن در لیست کیل از گروه حذف شد.", auto_delete=timer_delete)
    except Exception as e:pass

#status_filters
@bot.on_message_updates(filters.commands("وضعیت فیلترها", prefixes=""), filters.is_group)
async def check_filters_status(update: Updates):
    group_data = get_group_data(update.object_guid)
    timer_delete = group_data["timer_delete"]
    filters_status = group_data["filters_status"]
    warn_limit = group_data.get("warn_limit", 5)
    learning_filter_enabled = get_learning_data(update.object_guid)["enabled"]
    welcome_filter_enabled = filters_status.get("wellcome", False)
    farewell_filter_enabled = filters_status.get("farewell", False)
    status_message = (
        f"🔍 〚 وضعیت فیلترها 〛\n\n"
        f"📝 فیلتر کلمات: {'〔🔐〕' if filters_status['word_filter'] else '〔🔓〕'}\n"
        f"🔗 فیلتر لینک: {'〔🔐〕' if filters_status['link_filter'] else '〔🔓〕'}\n"
        f"🔄 فیلتر فوروارد: {'〔🔐〕' if filters_status['forward_filter'] else '〔🔓〕'}\n"
        f"💀 سیستم کیل: {'〔🔐〕' if filters_status['kill_system'] else '〔🔓〕'}\n"
        f"🎥 فیلتر گیف: {'〔🔐〕' if filters_status['gif_filter'] else '〔🔓〕'}\n"
        f"🖼️ فیلتر عکس: {'〔🔐〕' if filters_status['photo_filter'] else '〔🔓〕'}\n"
        f"🎙️ فیلتر ویس: {'〔🔐〕' if filters_status['voice_filter'] else '〔🔓〕'}\n"
        f"🎵 فیلتر موزیک: {'〔🔐〕' if filters_status['music_filter'] else '〔🔓〕'}\n"
        f"🎬 فیلتر ویدیو: {'〔🔐〕' if filters_status['video_filter'] else '〔🔓〕'}\n"
        f"🏷️ فیلتر هشتگ: {'〔🔐〕' if filters_status['hashtag_filter'] else '〔🔓〕'}\n"
        f"💬 فیلتر یادگیری: {'〔🔐〕' if learning_filter_enabled else '〔🔓〕'}\n"
        f"👾 فیلتر سخنگو: {'〔🔐〕' if filters_status['speak'] else '〔🔓〕'}\n"
        f"👋 فیلتر خوشامدگویی: {'〔🔐〕' if welcome_filter_enabled else '〔🔓〕'}\n"
        f"👋 فیلتر خداحافظی: {'〔🔐〕' if farewell_filter_enabled else '〔🔓〕'}\n\n"
        f"⚙️ تنظیمات گروه:\n"
        f"⚠️ حد اخطار: 「{warn_limit}」\n"
        f"⏱️ تایمر حذف پیام: 「{timer_delete} ثانیه」"
    )
    await update.reply(status_message, auto_delete=timer_delete)

#lock_filters
@bot.on_message_updates(filters.commands("قفل فیلترها", prefixes=""), filters.is_group)
async def lock_all_filters(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    timer_delete = group_data["timer_delete"]
	    filters_status = group_data["filters_status"]
	    for key in filters_status:
	        filters_status[key] = True
	    on_filters = len(filters_status)
	    off_filters = 0
	    data[update.object_guid]["filters_status"] = filters_status
	    save_data(data)
	    await update.reply(
	        "• وضعیت فیلترها:\n"
	        "〔 🔒 تمامی فیلترها قفل شدند. 〕\n\n"
	        + "「🔐」 تعداد فیلترهای روشن: 〔" + str(on_filters) + "〕\n"
	        + "「🔓」 تعداد فیلترهای خاموش: 〔" + str(off_filters) + "〕",
	        auto_delete=timer_delete
	    )

#unlock_filters
@bot.on_message_updates(filters.commands("بازکردن فیلترها", prefixes=""), filters.is_group)
async def unlock_all_filters(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    timer_delete = group_data["timer_delete"]
	    filters_status = group_data["filters_status"]
	    for key in filters_status:
	        filters_status[key] = False
	    on_filters = 0
	    off_filters = len(filters_status)
	    data[update.object_guid]["filters_status"] = filters_status
	    save_data(data)
	    await update.reply(
	        "• وضعیت فیلترها:\n"
	        "〔 🔓 تمامی فیلترها باز شدند. 〕\n\n"
	        + "「🔐」 تعداد فیلترهای روشن: 〔" + str(on_filters) + "〕\n"
	        + "「🔓」 تعداد فیلترهای خاموش: 〔" + str(off_filters) + "〕",
	        auto_delete=timer_delete
	    )
	
#change_status_filters
@bot.on_message_updates(filters.commands("تغییر وضعیت", prefixes=""), filters.is_group)
async def toggle_multiple_filters(update: Updates):
    if True in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
        group_data = get_group_data(update.object_guid)
        timer_delete = group_data.get("timer_delete", 30)
        filters_status = group_data["filters_status"]
        command_mapping = {
            "فیلتر کلمات": "word_filter",
            "فیلتر لینک": "link_filter",
            "فیلتر فوروارد": "forward_filter",
            "سیستم کیل": "kill_system",
            "فیلتر گیف": "gif_filter",
            "فیلتر عکس": "photo_filter",
            "فیلتر ویس": "voice_filter",
            "فیلتر موزیک": "music_filter",
            "فیلتر ویدیو": "video_filter",
            "فیلتر هشتگ": "hashtag_filter",
            "فیلتر یادگیری": "learning_filter",
            "فیلتر خوشامدگویی": "wellcome",
            "فیلتر خداحافظی": "farewell",
            "فیلتر سخنگو": "speak"
        }
        requested_changes = re.findall(
            r"(فیلتر کلمات|فیلتر لینک|فیلتر اخطار|فیلتر فوروارد|سیستم کیل|فیلتر گیف|فیلتر عکس|فیلتر ویس|فیلتر موزیک|فیلتر ویدیو|فیلتر هشتگ|فیلتر یادگیری|فیلتر خوشامدگویی|فیلتر خداحافظی|فیلتر سخنگو)",
            update.text
        )
        if not requested_changes:
            await update.reply("❗️ دستور اشتباه است. لطفاً فیلترهای صحیح را وارد کنید.", auto_delete=timer_delete)
            return
        changed_filters = []
        for filter_name in requested_changes:
            try:
                if filter_name == "فیلتر یادگیری":
                    learning_data = get_learning_data(update.object_guid)
                    learning_data["enabled"] = not learning_data["enabled"]
                    save_learning_data(update.object_guid, learning_data)
                    status = '🔐' if learning_data["enabled"] else '🔓'
                else:
                    key = command_mapping[filter_name]
                    filters_status[key] = not filters_status[key]
                    status = '🔐' if filters_status[key] else '🔓'
                changed_filters.append(f"• {filter_name} : 〔{status}〕")
            except KeyError:
                await update.reply(f"⚠️ فیلتر نامعتبر: {filter_name}. لطفاً دوباره بررسی کنید.", auto_delete=timer_delete)
        save_data(data)
        on_filters = sum(1 for value in filters_status.values() if value)
        off_filters = len(filters_status) - on_filters
        response_message = (
            "✔️ وضعیت فیلترهای زیر تغییر یافت:\n"
            + "\n".join(changed_filters)
            + f"\n\n「🔐」 تعداد فیلترهای روشن: 〔{on_filters}〕\n"
            + f"「🔓」 تعداد فیلترهای خاموش: 〔{off_filters}〕"
        )
        await update.reply(response_message, auto_delete=timer_delete)
    else:
        await update.reply("❌ شما مجوز تغییر این فیلترها را ندارید.", auto_delete=10)

@bot.on_message_updates(filters.text, filters.is_group)
async def smart_speaker(update: Updates):
    with open("SpeakD2.json", "r", encoding="utf-8") as file:
    	speaker_data = json.load(file)
    	group_data = get_group_data(update.object_guid)
    	speaker_enabled = group_data["filters_status"].get("speak", False)
    	if not speaker_enabled:
	        return
    	user_message = update.text.strip()
    	if user_message in speaker_data["0"]:
	            random_response = random.choice(speaker_data["0"][user_message])["answer"]
	            await update.reply(random_response)
	            return

#remove_filter_gif
@bot.on_message_updates(filters.gif,filters.is_group)
async def filter_gif(update: Updates):
    if False in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    if not update.author_guid in group_data["moaf"]:
		    filters_status = group_data["filters_status"]
		    timer_delete = group_data["timer_delete"]
		    if filters_status.get("gif_filter", False):
			    await update.delete()

#remove_filter_photo
@bot.on_message_updates(filters.photo,filters.is_group)
async def filter_photo(update: Updates):
    if False in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    if not update.author_guid in group_data["moaf"]:
		    filters_status = group_data["filters_status"]
		    timer_delete = group_data["timer_delete"]
		    if filters_status.get("photo_filter", False):
			    await update.delete()

#remove_filter_voice
@bot.on_message_updates(filters.voice,filters.is_group)
async def filter_voice(update: Updates):
    if False in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    if not update.author_guid in group_data["moaf"]:
		    filters_status = group_data["filters_status"]
		    timer_delete = group_data["timer_delete"]
		    if filters_status.get("voice_filter", False):
			    await update.delete()

#remove_filter_music
@bot.on_message_updates(filters.music,filters.is_group)
async def filter_music(update: Updates):
    if False in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    if not update.author_guid in group_data["moaf"]:
		    filters_status = group_data["filters_status"]
		    timer_delete = group_data["timer_delete"]
		    if filters_status.get("music_filter", False):
			    await update.delete()

#remove_filter_video
@bot.on_message_updates(filters.video,filters.is_group)
async def filter_video(update: Updates):
    if False in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    if not update.author_guid in group_data["moaf"]:
		    filters_status = group_data["filters_status"]
		    timer_delete = group_data["timer_delete"]
		    if filters_status.get("video_filter", False):
			    await update.delete()

#remove_filter_hashtag
@bot.on_message_updates(filters.is_group)
async def filter_hashtag(update: Updates):
    if False in await is_admin(group_guid=update.object_guid, user_guid=update.author_guid, update=update):
	    group_data = get_group_data(update.object_guid)
	    if not update.author_guid in group_data["moaf"]:
		    filters_status = group_data["filters_status"]
		    timer_delete = group_data["timer_delete"]
		    if filters_status.get("hashtag_filter", False) and "#" in update.text:
			    await update.delete()
    
bot.run()