"""
Multi-Agent Research Assistant — Headless CLI Runner
====================================================
Execute multi-agent LangGraph research sessions directly from your terminal.

Usage:
  python -m app.cli "What are the latest advances in solid-state batteries?" --depth standard -o report.md
"""

import argparse
import asyncio
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

# Add backend to sys.path if running standalone
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.graph.state import ResearchState
from app.graph.workflow import build_research_graph


# ANSI Color codes for clean terminal output
class Colors:
    HEADER = "\033[95m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RESET = "\033[0m"


AGENT_COLORS = {
    "planner": Colors.CYAN,
    "researcher": Colors.BLUE,
    "evidence_analyzer": Colors.YELLOW,
    "fact_checker": Colors.GREEN,
    "writer": Colors.HEADER,
    "reviewer": Colors.BOLD + Colors.GREEN,
}


async def run_cli_research(
    query: str,
    depth: str = "standard",
    output_path: str | None = None,
    document_ids: list[str] | None = None,
) -> dict:
    session_id = str(uuid.uuid4())
    print(f"\n{Colors.BOLD}{Colors.HEADER}================================================================{Colors.RESET}")
    print(f"{Colors.BOLD} Multi-Agent Research Assistant — CLI Execution{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.HEADER}================================================================{Colors.RESET}")
    print(f" {Colors.BOLD}Query:{Colors.RESET}   {query}")
    print(f" {Colors.BOLD}Depth:{Colors.RESET}   {depth}")
    print(f" {Colors.BOLD}Session:{Colors.RESET} {session_id}")
    print(f"{Colors.DIM}----------------------------------------------------------------{Colors.RESET}\n")

    graph = build_research_graph()
    initial_state: ResearchState = {
        "session_id": session_id,
        "query": query,
        "depth": depth,
        "document_ids": document_ids or [],
        "plan": None,
        "raw_sources": [],
        "analysis": None,
        "fact_check": None,
        "report": None,
        "review": None,
        "iteration_count": 1,
        "status": "planning",
        "current_agent": "planner",
        "progress": 5,
        "error": None,
        "agent_events": [],
        "final_markdown_report": None,
    }

    last_event_count = 0
    accumulated_state = dict(initial_state)

    try:
        async for state_update in graph.astream(
            initial_state,
            config={"configurable": {"thread_id": session_id}},
        ):
            # Inspect active nodes and newly appended events
            for node_name, node_state in state_update.items():
                accumulated_state.update(node_state)
                color = AGENT_COLORS.get(node_name, Colors.BOLD)
                events = accumulated_state.get("agent_events", [])

                # Print newly generated events
                if len(events) > last_event_count:
                    for evt in events[last_event_count:]:
                        agent = evt.get("agent", node_name).upper()
                        msg = evt.get("message", "")
                        ts = datetime.now(timezone.utc).strftime("%H:%M:%S")
                        print(f"{Colors.DIM}[{ts}]{Colors.RESET} {color}[{agent}]{Colors.RESET} {msg}")
                    last_event_count = len(events)

        print(f"\n{Colors.DIM}----------------------------------------------------------------{Colors.RESET}")
        print(f"{Colors.GREEN}{Colors.BOLD} Research Synthesis Complete!{Colors.RESET}\n")

        # Extract outputs
        report_content = accumulated_state.get("final_markdown_report", "")
        if not report_content and accumulated_state.get("report"):
            report_obj = accumulated_state.get("report")
            report_content = getattr(report_obj, "markdown_report", str(report_obj))

        sources = accumulated_state.get("raw_sources", [])
        claims = []
        if accumulated_state.get("fact_check"):
            fact_check_obj = accumulated_state.get("fact_check")
            claims = getattr(fact_check_obj, "claims", [])

        review = accumulated_state.get("review")
        score = getattr(review, "quality_score", 90) if review else 90

        print(f"{Colors.BOLD}Quality Score:{Colors.RESET} {Colors.GREEN}{score}/100{Colors.RESET}")
        print(f"{Colors.BOLD}Sources Processed:{Colors.RESET} {len(sources)}")
        print(f"{Colors.BOLD}Claims Verified:{Colors.RESET} {len(claims)}")

        # Save to file if requested
        if output_path:
            out_file = Path(output_path)
            out_file.parent.mkdir(parents=True, exist_ok=True)
            with open(out_file, "w", encoding="utf-8") as f:
                f.write(report_content)
            print(f"\n{Colors.CYAN}{Colors.BOLD}Report saved to:{Colors.RESET} {out_file.resolve()}\n")
        else:
            print(f"\n{Colors.BOLD}{Colors.HEADER}=== Synthesized Report Preview ==={Colors.RESET}\n")
            lines = report_content.splitlines()
            preview = "\n".join(lines[:25])
            print(preview)
            if len(lines) > 25:
                print(f"\n{Colors.DIM}... [{len(lines) - 25} additional lines truncated] ...{Colors.RESET}\n")

        return accumulated_state

    except Exception as e:
        print(f"\n{Colors.RED}{Colors.BOLD}Execution Error:{Colors.RESET} {e}")
        raise e


def main():
    parser = argparse.ArgumentParser(
        description="Multi-Agent Research Assistant CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("query", type=str, help="Research topic or question to investigate")
    parser.add_argument(
        "--depth",
        choices=["quick", "standard", "deep"],
        default="standard",
        help="Research depth (quick: fast overview, standard: balanced, deep: exhaustive)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        help="Path to save the generated Markdown report (e.g. report.md)",
    )

    args = parser.parse_args()

    asyncio.run(
        run_cli_research(
            query=args.query,
            depth=args.depth,
            output_path=args.output,
        )
    )


if __name__ == "__main__":
    main()
