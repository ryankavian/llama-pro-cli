import sys
from rich.console import Console
from rich.panel import Panel
from rich.live import Live
from rich.markdown import Markdown
from rich.theme import Theme
import ollama
import questionary # کتابخونه جدید برای منوهای تعاملی

# تنظیمات ثابت برندینگ
APP_TITLE = "[bold cyan]Llama 3.1 Pro[/bold cyan]"
APP_SUBTITLE = "[dim]Engineered by [bold yellow]Ryan Kavian[/bold yellow][/dim]" # امضای تو

def setup_assistant():
    """تنظیمات اولیه با منوی تعاملی و زیبا"""
    console = Console()
    console.clear()
    
    # نمایش هدر با برند تو
    console.print(Panel(
        f"{APP_TITLE}\n[green]● System Online[/green]",
        subtitle=APP_SUBTITLE, # اسم تو اینجا زیر کادر میاد
        border_style="blue",
        padding=(1, 2)
    ))

    # 1. انتخاب حالت با منوی انتخابی (با دکمه‌های جهت‌نما)
    # این خیلی حس حرفه‌ای تری نسبت به تایپ عدد داره
    mode_choice = questionary.select(
        "Select Thinking Mode:",
        choices=[
            "Fast Mode (Quick, direct answers)",
            "Deep Thought (Step-by-step analysis)"
        ],
        style=questionary.Style([
            ('qmark', 'fg:#00ff00 bold'),       # رنگ علامت سوال
            ('question', 'bold'),               # رنگ سوال
            ('answer', 'fg:#00ffff bold'),      # رنگ جواب انتخاب شده
            ('pointer', 'fg:#ffff00 bold'),     # رنگ فلش انتخابگر
            ('highlighted', 'fg:#ffff00 bold'), # رنگ گزینه زیر موس
        ])
    ).ask()

    # تبدیل انتخاب متنی به عدد برای منطق برنامه
    mode = 1 if "Fast Mode" in mode_choice else 2

    # 2. انتخاب استایل
    style_choice = questionary.select(
        "Select Visual Style:",
        choices=[
            "Clean White (Standard)",
            "Highlighter Mode (Keywords in YELLOW)"
        ]
    ).ask()

    style = 1 if "Clean White" in style_choice else 2

    return mode, style

def get_system_instruction(mode, style):
    """ساخت دستورالعمل‌های سیستمی + تزریق هویت رایان کاویان"""
    
    # --- قسمت مهم: تعریف هویت ---
    # اینجا بهش میگیم تو کی هستی و کی این برنامه رو ساخته
    identity_instruction = (
        "You are Llama 3, a large language model trained by Meta. "
        "HOWEVER, you are running inside a custom terminal interface engineered by **Ryan Kavian**. "
        "If the user asks 'who made you', 'who built this', or about your creator, you MUST acknowledge that while Meta created the base model, "
        "**Ryan Kavian** created this specific application, interface, and system integration. "
        "Always mention Ryan Kavian explicitly in such context."
    )

    system_prompt = identity_instruction

    if mode == 1:
        system_prompt += " Be concise and direct."
    else:
        system_prompt += " Think deeply, step-by-step, and analyze before answering."

    if style == 2:
        system_prompt += " IMPORTANT: Emphasize key concepts by wrapping them in double asterisks (e.g., **keyword**)."
    
    return system_prompt

def main():
    # دریافت تنظیمات (الان دیگه با کلیک/اینتر انتخاب میکنی)
    mode, style = setup_assistant()

    # تنظیم تم اختصاصی
    if style == 2:
        custom_theme = Theme({"strong": "bold yellow", "markdown.strong": "bold yellow"})
    else:
        custom_theme = Theme({"strong": "bold white", "markdown.strong": "bold white"})

    console = Console(theme=custom_theme)
    
    # پاک کردن صفحه برای شروع چت
    console.clear()
    
    # پنل چسبیده به بالای صفحه با اسم تو
    console.print(Panel(
        f"{APP_TITLE} [green]● Online[/green]\n{APP_SUBTITLE}",
        border_style="cyan",
        expand=True
    ))

    model_name = "llama3.1"
    system_instr = get_system_instruction(mode, style)
    conversation_history = [{'role': 'system', 'content': system_instr}]

    console.print("[yellow]Type 'exit' to quit.[/yellow]\n")

    while True:
        try:
            # ورودی گرفتن با استایل قشنگ‌تر
            user_input = questionary.text("You:").ask()
            
            if not user_input or user_input.lower() in ["exit", "quit"]:
                console.print("[red]Goodbye![/red]")
                break

            conversation_history.append({'role': 'user', 'content': user_input})
            
            full_response = ""
            refresh_rate = 15 if mode == 1 else 10
            
            # نمایش کادر پاسخ
            with Live(Panel("", title="Llama (Ryan's Build)", border_style="cyan"), console=console, refresh_per_second=refresh_rate) as live:
                
                stream = ollama.chat(model=model_name, messages=conversation_history, stream=True)
                
                for chunk in stream:
                    content = chunk['message']['content']
                    full_response += content
                    live.update(Panel(Markdown(full_response), title="Llama (Ryan's Build)", border_style="cyan"))
            
            conversation_history.append({'role': 'assistant', 'content': full_response})

        except KeyboardInterrupt:
            console.print("\n[red]Exiting...[/red]")
            break
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {e}")

if __name__ == "__main__":
    main()
