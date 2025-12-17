import sys
from rich.console import Console
from rich.panel import Panel
from rich.live import Live
from rich.markdown import Markdown
from rich.theme import Theme
import ollama
import questionary 

# --- Branding Constants ---
APP_TITLE = "[bold cyan]Llama 3.1 Pro[/bold cyan]"
APP_SUBTITLE = "[dim]Engineered by [bold yellow]Ryan Kavian[/bold yellow][/dim]"

def setup_assistant():
    """
    Initializes the assistant settings using an interactive menu.
    Returns:
        mode (int): 1 for Fast Mode, 2 for Deep Thought.
        style (int): 1 for Clean White, 2 for Highlighter.
    """
    console = Console()
    console.clear()
    
    # Display the header with your branding
    console.print(Panel(
        f"{APP_TITLE}\n[green]● System Online[/green]",
        subtitle=APP_SUBTITLE,
        border_style="blue",
        padding=(1, 2)
    ))

    # 1. Select Thinking Mode
    mode_choice = questionary.select(
        "Select Thinking Mode:",
        choices=[
            "Fast Mode (Quick, direct answers)",
            "Deep Thought (Step-by-step analysis)"
        ],
        style=questionary.Style([
            ('qmark', 'fg:#00ff00 bold'),       
            ('question', 'bold'),               
            ('answer', 'fg:#00ffff bold'),      
            ('pointer', 'fg:#ffff00 bold'),     
            ('highlighted', 'fg:#ffff00 bold'), 
        ])
    ).ask()

    # Convert text selection to integer logic
    mode = 1 if "Fast Mode" in mode_choice else 2

    # 2. Select Visual Style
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
    """
    Generates the system prompt based on user settings and injects developer identity.
    """
    
    # --- Identity Injection ---
    # Ensures the model acknowledges Ryan Kavian as the creator of this interface.
    identity_instruction = (
        "You are Llama 3, a large language model trained by Meta. "
        "HOWEVER, you are running inside a custom terminal interface engineered by **Ryan Kavian**. "
        "If the user asks 'who made you', 'who built this', or about your creator, you MUST acknowledge that while Meta created the base model, "
        "**Ryan Kavian** created this specific application, interface, and system integration. "
        "Always mention Ryan Kavian explicitly in such contexts."
    )

    system_prompt = identity_instruction

    # Add mode instructions
    if mode == 1:
        system_prompt += " Be concise, direct, and to the point."
    else:
        system_prompt += " Think deeply and step-by-step. Analyze the user's query thoroughly before answering."

    # Add style instructions (formatting rules)
    if style == 2:
        system_prompt += " IMPORTANT: Emphasize key concepts, entities, and main ideas by wrapping them in double asterisks (e.g., **keyword**)."
    
    return system_prompt

def main():
    # Get user configuration
    mode, style = setup_assistant()

    # Set custom theme for syntax highlighting
    if style == 2:
        custom_theme = Theme({"strong": "bold yellow", "markdown.strong": "bold yellow"})
    else:
        custom_theme = Theme({"strong": "bold white", "markdown.strong": "bold white"})

    console = Console(theme=custom_theme)
    
    # Clear screen and show the main chat interface
    console.clear()
    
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
            # Get user input
            user_input = questionary.text("You:").ask()
            
            if not user_input or user_input.lower() in ["exit", "quit"]:
                console.print("[red]Goodbye![/red]")
                break

            conversation_history.append({'role': 'user', 'content': user_input})
            
            full_response = ""
            # Adjust refresh rate based on mode for better UX
            refresh_rate = 15 if mode == 1 else 10
            
            # Display the streaming response in a Live Panel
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
