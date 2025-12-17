import typer
from typing import List
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from .services import CourseFinder

app = typer.Typer()
console = Console()

@app.command()
def search(topic: List[str] = typer.Argument(..., help="Tema a buscar")):
    """
    Busca cursos en Udemy sobre un tema específico usando IA.
    """
    topic_str = " ".join(topic)
    try:
        finder = CourseFinder()
        with console.status(f"[bold green]Buscando y analizando cursos sobre '{topic_str}'...[/bold green]"):
            courses = finder.find_courses(topic_str)
            
        if not courses:
            console.print(Panel("No se encontraron cursos relevantes.", title="Resultados", style="red"))
            return

        table = Table(title=f"Cursos Recomendados: {topic_str}", show_lines=True)
        table.add_column("Título", style="cyan", width=30)
        table.add_column("Nivel", style="magenta", width=15)
        table.add_column("Precio", style="green", width=10)
        table.add_column("Descripción", style="white")
        table.add_column("Link", style="blue", overflow="fold", width=20)

        for course in courses:
            table.add_row(
                course.title,
                course.level,
                course.price,
                course.description,
                f"[link={course.url}]Ver Curso[/link]"
            )

        console.print(table)

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")

if __name__ == "__main__":
    app()
