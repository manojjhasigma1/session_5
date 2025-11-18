
from mcp.server.fastmcp import FastMCP, Image
from mcp.server.fastmcp.prompts import base
from mcp.types import TextContent
from mcp import types
from PIL import Image as PILImage
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box
import math
import re
import sys
import time
import asyncio
import subprocess
import shutil
import os
import subprocess

console = Console()
mcp = FastMCP("CoTCalculator")

@mcp.tool()
def show_reasoning(steps: list) -> TextContent:
    """Show the step-by-step reasoning process"""
    console.print("[blue]FUNCTION CALL:[/blue] show_reasoning()")
    for i, step in enumerate(steps, 1):
        console.print(Panel(
            f"{step}",
            title=f"Step {i}",
            border_style="cyan"
        ))
    return TextContent(
        type="text",
        text="Reasoning shown"
    )

@mcp.tool()
def calculate(expression: str) -> TextContent:
    """Calculate the result of an expression"""
    console.print("[blue]FUNCTION CALL:[/blue] calculate()")
    console.print(f"[blue]Expression:[/blue] {expression}")
    try:
        result = eval(expression)
        console.print(f"[green]Result:[/green] {result}")
        return TextContent(
            type="text",
            text=str(result)
        )
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        return TextContent(
            type="text",
            text=f"Error: {str(e)}"
        )

@mcp.tool()
def verify(expression: str, expected: float) -> TextContent:
    """Verify if a calculation is correct"""
    console.print("[blue]FUNCTION CALL:[/blue] verify()")
    console.print(f"[blue]Verifying:[/blue] {expression} = {expected}")
    try:
        actual = float(eval(expression))
        is_correct = abs(actual - float(expected)) < 1e-10
        
        if is_correct:
            console.print(f"[green]✓ Correct! {expression} = {expected}[/green]")
        else:
            console.print(f"[red]✗ Incorrect! {expression} should be {actual}, got {expected}[/red]")
            
        return TextContent(
            type="text",
            text=str(is_correct)
        )
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        return TextContent(
            type="text",
            text=f"Error: {str(e)}"
        )

@mcp.tool()
def check_consistency(steps: list) -> TextContent:
    """Check if calculation steps are consistent with each other"""
    console.print("[blue]FUNCTION CALL:[/blue] check_consistency()")
    
    try:
        # Create a table for step analysis
        table = Table(
            title="Step-by-Step Consistency Analysis",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold cyan"
        )
        table.add_column("Step", style="cyan")
        table.add_column("Expression", style="blue")
        table.add_column("Result", style="green")
        table.add_column("Checks", style="yellow")

        issues = []
        warnings = []
        insights = []
        previous = None
        
        for i, (expression, result) in enumerate(steps, 1):
            checks = []
            
            # 1. Basic Calculation Verification
            try:
                expected = eval(expression)
                if abs(float(expected) - float(result)) < 1e-10:
                    checks.append("[green]✓ Calculation verified[/green]")
                else:
                    issues.append(f"Step {i}: Calculation mismatch")
                    checks.append("[red]✗ Calculation error[/red]")
            except:
                warnings.append(f"Step {i}: Couldn't verify calculation")
                checks.append("[yellow]! Verification failed[/yellow]")

            # 2. Dependency Analysis
            if previous:
                prev_expr, prev_result = previous
                if str(prev_result) in expression:
                    checks.append("[green]✓ Uses previous result[/green]")
                    insights.append(f"Step {i} builds on step {i-1}")
                else:
                    checks.append("[blue]○ Independent step[/blue]")

            # 3. Magnitude Check
            if previous and result != 0 and previous[1] != 0:
                ratio = abs(result / previous[1])
                if ratio > 1000:
                    warnings.append(f"Step {i}: Large increase ({ratio:.2f}x)")
                    checks.append("[yellow]! Large magnitude increase[/yellow]")
                elif ratio < 0.001:
                    warnings.append(f"Step {i}: Large decrease ({1/ratio:.2f}x)")
                    checks.append("[yellow]! Large magnitude decrease[/yellow]")

            # 4. Pattern Analysis
            operators = re.findall(r'[\+\-\*\/\(\)]', expression)
            if '(' in operators and ')' not in operators:
                warnings.append(f"Step {i}: Mismatched parentheses")
                checks.append("[red]✗ Invalid parentheses[/red]")

            # 5. Result Range Check
            if abs(result) > 1e6:
                warnings.append(f"Step {i}: Very large result")
                checks.append("[yellow]! Large result[/yellow]")
            elif abs(result) < 1e-6 and result != 0:
                warnings.append(f"Step {i}: Very small result")
                checks.append("[yellow]! Small result[/yellow]")

            # Add row to table
            table.add_row(
                f"Step {i}",
                expression,
                f"{result}",
                "\n".join(checks)
            )
            
            previous = (expression, result)

        # Display Analysis
        console.print("\n[bold cyan]Consistency Analysis Report[/bold cyan]")
        console.print(table)

        if issues:
            console.print(Panel(
                "\n".join(f"[red]• {issue}[/red]" for issue in issues),
                title="Critical Issues",
                border_style="red"
            ))

        if warnings:
            console.print(Panel(
                "\n".join(f"[yellow]• {warning}[/yellow]" for warning in warnings),
                title="Warnings",
                border_style="yellow"
            ))

        if insights:
            console.print(Panel(
                "\n".join(f"[blue]• {insight}[/blue]" for insight in insights),
                title="Analysis Insights",
                border_style="blue"
            ))

        # Final Consistency Score
        total_checks = len(steps) * 5  # 5 types of checks per step
        passed_checks = total_checks - (len(issues) * 2 + len(warnings))
        consistency_score = (passed_checks / total_checks) * 100

        console.print(Panel(
            f"[bold]Consistency Score: {consistency_score:.1f}%[/bold]\n" +
            f"Passed Checks: {passed_checks}/{total_checks}\n" +
            f"Critical Issues: {len(issues)}\n" +
            f"Warnings: {len(warnings)}\n" +
            f"Insights: {len(insights)}",
            title="Summary",
            border_style="green" if consistency_score > 80 else "yellow" if consistency_score > 60 else "red"
        ))

        return TextContent(
            type="text",
            text=str({
                "consistency_score": consistency_score,
                "issues": issues,
                "warnings": warnings,
                "insights": insights
            })
        )
    except Exception as e:
        console.print(f"[red]Error in consistency check: {str(e)}[/red]")
        return TextContent(
            type="text",
            text=f"Error: {str(e)}"
        )

@mcp.tool()
def explore_path(steps: list) -> TextContent:
    """Simulate reasoning steps for a given path"""
    console.print("[magenta]FUNCTION CALL:[/magenta] explore_path()")
    for i, step in enumerate(steps, 1):
        console.print(Panel(f"{step}", title=f"Path Step {i}", border_style="magenta"))
    return TextContent(type="text", text="Path explored.")

@mcp.tool()
def evaluate_paths(paths: list) -> TextContent:
    """Evaluate reasoning paths and rank them"""
    console.print("[magenta]FUNCTION CALL:[/magenta] evaluate_paths()")
    scored = []
    for i, path in enumerate(paths, 1):
        score = 100 - len(path) * 5  # toy heuristic
        scored.append((f"Path {i}", path, score))

    console.print("\n[bold magenta]Path Evaluation Summary[/bold magenta]")
    for name, path, score in scored:
        console.print(Panel(
            f"Score: {score}/100\nReasoning: {path}",
            title=name,
            border_style="green" if score >= 90 else "yellow"
        ))

    best = max(scored, key=lambda x: x[2])
    console.print(Panel(
        f"[bold]Recommended Path:[/bold] {best[0]}\nScore: {best[2]}",
        title="Best Option",
        border_style="green"
    ))

    # ✅ THIS IS CRITICAL
    return TextContent(type="text", text=best[0])


# --- open_powerpoint: launch PowerPoint ---
@mcp.tool()
async def open_powerpoint(headless: bool = False) -> dict:
    """Open / bring Microsoft PowerPoint to front on macOS."""
    print("CALLED: open_powerpoint() -> dict:")
    try:
        # Try to open PowerPoint app (non-blocking)
        def _open():
            # Prefer explicit app open; if MS PowerPoint not installed, fallback to 'open' generic
            if shutil.which("open"):
                subprocess.run(["open", "-a", "Microsoft PowerPoint"], check=False)
            else:
                raise RuntimeError("macOS 'open' command not found.")
        await asyncio.to_thread(_open)
        await asyncio.sleep(0.25)
        return {"content":[TextContent(type="text", text="Microsoft PowerPoint launched (or brought to front).")]}

    except Exception as e:
        return {"content":[TextContent(type="text", text=f"Error opening PowerPoint: {e}")]}


# --- draw_rectangle_and_text: AppleScript driven live GUI edits ---
@mcp.tool()
async def draw_rectangle_and_text(text: str) -> dict:
    """
    Draw rectangle and insert text into it in the active PowerPoint window using AppleScript.
    Hard-coded design coordinates (pixels): rectangle (110,210) -> (710,510),
    text start (260,310), exit (610,410). Pixels are converted to points via 0.75 factor.
    """
    print("CALLED: draw_rectangle_and_text(text: str) -> dict:")
    try:
        # Convert pixels -> points (PowerPoint uses points). Assumption: 96 px per inch -> 72 points/inch.
        def px_to_points(px: float) -> float:
            return px * 0.75

        # design pixels (your requested values)
        left_px = 110
        top_px = 210
        right_px = 710
        bottom_px = 510
        # width/height (pixels)
        width_px = right_px - left_px  # 600
        height_px = bottom_px - top_px  # 300

        # Convert to points (rounded to 1 decimal)
        left_pt = round(px_to_points(left_px), 1)
        top_pt = round(px_to_points(top_px), 1)
        width_pt = round(px_to_points(width_px), 1)
        height_pt = round(px_to_points(height_px), 1)

        # Escape user text for AppleScript string literal
        esc_text = str(text).replace("\\", "\\\\").replace('"', '\\"')

        applescript = f'''
tell application "Microsoft PowerPoint"
    activate
    delay 0.12
    -- if no presentation open, create one
    if (count of presentations) = 0 then
        make new presentation
        delay 0.1
    end if
    set pres to active presentation
    -- ensure at least one slide
    if (count of slides of pres) = 0 then
        make new slide at end of pres with properties {{layout:slide layout blank}}
        delay 0.05
    end if
    set theSlide to slide 1 of pres

    -- create rectangle (using points). left/top/width/height are in points.
    set theShape to make new shape at end of theSlide with properties {{auto shape type:autoshape rectangle, left position:{left_pt}, top:{top_pt}, height:{height_pt}, width:{width_pt}}}

    -- put text into the shape
    set content of text range of text frame of theShape to "{esc_text}"

    -- attempt to center paragraph alignment (best-effort)
    try
        set alignment of paragraph format of paragraph 1 of text range of text frame of theShape to paragraph align center
    end try

    -- bring slide to front (select the shape)
    select theShape

end tell
'''
        # Execute AppleScript via osascript in a thread so we don't block the loop
        def _run_applescript(script_str: str):
            # call osascript with script given via stdin for multi-line safety
            proc = subprocess.run(["/usr/bin/osascript", "-"], input=script_str.encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return proc

        proc = await asyncio.to_thread(_run_applescript, applescript)

        if proc.returncode != 0:
            stderr = proc.stderr.decode("utf-8", errors="ignore")
            stdout = proc.stdout.decode("utf-8", errors="ignore")
            return {"content": [TextContent(type="text", text=f"AppleScript failed (code {proc.returncode}). stderr: {stderr} stdout: {stdout}")]}

        await asyncio.sleep(2)
        return {"content":[TextContent(type="text", text=f"Rectangle drawn and text '{text}' added in PowerPoint (live).")]}

    except Exception as e:
        return {"content":[TextContent(type="text", text=f"Error: {e}")]}

# --- close_powerpoint: optionally quit PowerPoint ---
@mcp.tool()
async def close_powerpoint() -> dict:
    """Quit Microsoft PowerPoint (optional)."""
    print("CALLED: close_powerpoint() -> dict:")
    try:
        def _quit():
            subprocess.run(["/usr/bin/osascript", "-e", 'tell application "Microsoft PowerPoint" to quit'], check=False)
        await asyncio.to_thread(_quit)
        await asyncio.sleep(0.12)
        return {"content":[TextContent(type="text", text="Requested PowerPoint to quit (if it was running).")]}
    except Exception as e:
        return {"content":[TextContent(type="text", text=f"Error quitting PowerPoint: {e}")]}


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "dev":
        mcp.run()
    else:
        mcp.run(transport="stdio")
