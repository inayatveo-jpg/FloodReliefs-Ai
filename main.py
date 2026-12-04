import argparse,json,sys
from config import DATABASE_PATH, DATA_DIR
from core.engine import ReliefEngine
from core.trace_manager import format_trace
def main():
    parser=argparse.ArgumentParser(description="FloodRelief AI — smart disaster relief planning")
    parser.add_argument("--input",required=True,help="TXT file containing one or more messages")
    parser.add_argument("--json",dest="json_path",help="Optional JSON export path")
    parser.add_argument("--pdf",dest="pdf_path",help="Optional PDF report path")
    args=parser.parse_args()
    try:
        state=ReliefEngine(DATABASE_PATH).process_file(args.input)
        output=json.dumps(state,ensure_ascii=False,indent=2,default=str)
        print(output)
        if args.json_path:
            from pathlib import Path
            Path(args.json_path).write_text(output,encoding="utf-8")
        if args.pdf_path:
            from core.pdf_export import export_pdf
            export_pdf(state, args.pdf_path)
        print("\nRun status:",state["last_run"]["status"])
        if state.get("traces"): print(state["traces"][-1]["text"])
    except Exception as exc:
        print(f"ERROR: {exc}",file=sys.stderr); return 1
    return 0
if __name__=="__main__": raise SystemExit(main())
