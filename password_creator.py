"""
Password Creator  |  پروژه ساخت رمز عبور
=========================================
حالت اجرا: IDE / ترمینال  (PyCharm, VS Code, ... :  python password_creator.py)

برنامه ۷ سوال از کاربر می‌پرسد و بعد از اعتبارسنجی، تعدادی رمز عبور
تصادفی تولید می‌کند. خروجی دقیقاً به شکل نمونه‌ی روی تخته است:

    b4@6#am1 8        <- رمز عبور + طول آن

محدودیت‌های خواسته‌شده در صورت پروژه (اسلاید):
    ۱) تعداد پسوردها باید عدد زوج باشد.
    ۲) حداقل طول نباید کمتر از ۶ باشد.
    ۳) حداکثر طول باید بزرگ‌تر یا مساوی حداقل طول باشد.
    ۴..۷) فقط yes/no (یا y/n) با هر ترکیبی از حروف بزرگ و کوچک.
    * اگر به هر چهار سوال ۴ تا ۷ جواب no داده شود، دوباره پرسیده می‌شود.
    * کاراکترها می‌توانند تکرار شوند.
"""

import random
import string

# ---------------------------------------------------------------------------
# تنظیمات برنامه (قابل تغییر)
# ---------------------------------------------------------------------------

# حداقلِ مجاز برای «حداقل طول» — محدودیت سوال ۲
MIN_LENGTH_FLOOR = 6

# محدودیت سوال ۱: تعداد پسوردها زوج باشد؟ (اگر اسلاید را مبنا بگیریم: True)
REQUIRE_EVEN_COUNT = True

# هر رمز عبور حتماً یک کاراکتر از هر گروه انتخاب‌شده داشته باشد
ENSURE_EACH_CLASS = True

# نمایش شماره‌ی ردیف کنار هر رمز عبور
SHOW_INDEX = True

# گروه‌های کاراکتری: کلید -> مجموعه کاراکترهای مجاز
CHARACTER_SETS = {
    "lowercase": string.ascii_lowercase,      # a-z
    "uppercase": string.ascii_uppercase,      # A-Z
    "numbers": string.digits,                 # 0-9
    "symbols": string.punctuation,            # !"#$%&'()*+,-./:;<=>?@[\]^_`{|}~
}

YES_WORDS = {"y", "yes"}
NO_WORDS = {"n", "no"}


# ---------------------------------------------------------------------------
# توابع اعتبارسنجی ورودی‌ها
# ---------------------------------------------------------------------------

def ask_positive_int(prompt, input_fn, output_fn):
    """یک عدد صحیح مثبت می‌گیرد (حلقه تا وقتی ورودی درست باشد)."""
    while True:
        raw = input_fn(prompt).strip()
        if not raw.isdigit():
            output_fn("  ! خطا: فقط یک عدد صحیح مثبت وارد کنید.")
            continue
        value = int(raw)
        if value <= 0:
            output_fn("  ! خطا: عدد باید بزرگ‌تر از صفر باشد.")
            continue
        return value


def ask_count(input_fn=input, output_fn=print):
    """سوال ۱ — تعداد پسوردها (محدودیت: عدد زوج)."""
    while True:
        count = ask_positive_int("1) num of passwords? ", input_fn, output_fn)
        if REQUIRE_EVEN_COUNT and count % 2 != 0:
            output_fn("  ! محدودیت سوال ۱: تعداد پسوردها باید عدد زوج باشد.")
            continue
        return count


def ask_min_length(input_fn=input, output_fn=print):
    """سوال ۲ — حداقل طول (محدودیت: کوچک‌تر از MIN_LENGTH_FLOOR نباشد)."""
    while True:
        length = ask_positive_int("2) minimum length? ", input_fn, output_fn)
        if length < MIN_LENGTH_FLOOR:
            output_fn(f"  ! محدودیت سوال ۲: حداقل طول نمی‌تواند کمتر از {MIN_LENGTH_FLOOR} باشد.")
            continue
        return length


def ask_max_length(min_length, input_fn=input, output_fn=print):
    """سوال ۳ — حداکثر طول (محدودیت: بزرگ‌تر یا مساوی حداقل طول)."""
    while True:
        length = ask_positive_int("3) maximum length? ", input_fn, output_fn)
        if length < min_length:
            output_fn("  ! محدودیت سوال ۳: حداکثر طول باید بزرگ‌تر یا مساوی حداقل طول باشد.")
            continue
        return length


def ask_yes_no(prompt, input_fn=input, output_fn=print):
    """سوالات ۴ تا ۷ — فقط yes/no (یا y/n) با هر ترکیبی از حروف بزرگ و کوچک."""
    while True:
        raw = input_fn(prompt).strip().lower()
        if raw in YES_WORDS:
            return True
        if raw in NO_WORDS:
            return False
        output_fn("  ! فقط yes یا no (یا y/n) قابل قبول است.")


def ask_character_options(input_fn=input, output_fn=print):
    """سوالات ۴ تا ۷ — اگر هر چهار جواب no باشد، دوباره پرسیده می‌شود."""
    while True:
        options = {
            "lowercase": ask_yes_no("4) use lowercase? (yes/no) ", input_fn, output_fn),
            "uppercase": ask_yes_no("5) use uppercase? (yes/no) ", input_fn, output_fn),
            "numbers": ask_yes_no("6) use numbers?   (yes/no) ", input_fn, output_fn),
            "symbols": ask_yes_no("7) use symbols?   (yes/no) ", input_fn, output_fn),
        }
        if any(options.values()):
            return options
        output_fn("  ! به هر چهار سوال «no» جواب دادید؛ باید حداقل یکی yes باشد. دوباره می‌پرسم:")


# ---------------------------------------------------------------------------
# تولید رمز عبور
# ---------------------------------------------------------------------------

def build_pool(options):
    """از روی گزینه‌های انتخاب‌شده، استخر کاراکترها و گروه‌های الزامی را می‌سازد."""
    pool = ""
    required_groups = []
    for key, enabled in options.items():
        if enabled:
            group = CHARACTER_SETS[key]
            pool += group
            required_groups.append(group)
    return pool, required_groups


def generate_password(length, pool, required_groups):
    """یک رمز عبور به طول مشخص می‌سازد (کاراکترها می‌توانند تکرار شوند)."""
    if not ENSURE_EACH_CLASS or length < len(required_groups):
        return "".join(random.choice(pool) for _ in range(length))

    chars = [random.choice(group) for group in required_groups]      # یک کاراکتر از هر گروه
    chars += [random.choice(pool) for _ in range(length - len(chars))]  # بقیه از کل استخر
    random.shuffle(chars)                                            # جای کاراکترها را به هم می‌ریزد
    return "".join(chars)


def generate_passwords(count, min_length, max_length, options):
    """لیستی از (رمز عبور، طول) تولید می‌کند؛ طول هر رمز تصادفی بین min و max است."""
    pool, required_groups = build_pool(options)
    passwords = []
    for _ in range(count):
        length = random.randint(min_length, max_length)
        passwords.append((generate_password(length, pool, required_groups), length))
    return passwords


# ---------------------------------------------------------------------------
# اجرای اصلی
# ---------------------------------------------------------------------------

def main(input_fn=input, output_fn=print):
    output_fn("=" * 46)
    output_fn("             Password Creator")
    output_fn("=" * 46)

    count = ask_count(input_fn, output_fn)
    min_length = ask_min_length(input_fn, output_fn)
    max_length = ask_max_length(min_length, input_fn, output_fn)
    options = ask_character_options(input_fn, output_fn)

    output_fn("-" * 46)
    for index, (password, length) in enumerate(
        generate_passwords(count, min_length, max_length, options), start=1
    ):
        prefix = f"{index}) " if SHOW_INDEX else ""
        output_fn(f"{prefix}{password} {length}")
    output_fn("-" * 46)

    enabled = [key for key, value in options.items() if value]
    output_fn(f"تعداد پسوردهای تولیدشده: {count}")
    output_fn(f"طول‌ها: {min_length} تا {max_length}  |  گروه‌های فعال: {', '.join(enabled)}")


if __name__ == "__main__":
    main()
