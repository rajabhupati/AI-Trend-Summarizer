import argparse, os, json, pathlib
from src.pipeline import collect, summarize_items, render_markdown
from datetime import datetime

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=int, default=2, help='Recency window in days')
    ap.add_argument('--max-items', type=int, default=50, help='Max items to include')
    ap.add_argument('--min-score', type=float, default=0.0, help='Minimum trending score filter')
    ap.add_argument('--output-dir', default='reports', help='Directory for output')
    args = ap.parse_args()

    items = collect(days=args.days, max_items=args.max_items)
    items = [i for i in items if i.get('score',0) >= args.min_score]
    summarized = summarize_items(items, max_items=args.max_items)

    outdir = pathlib.Path(args.output_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.utcnow().strftime('%Y-%m-%d')
    md_path = outdir / f"{stamp}.md"
    json_path = outdir / f"{stamp}.json"

    md = render_markdown(summarized)
    md_path.write_text(md, encoding='utf-8')
    json_path.write_text(json.dumps(summarized, indent=2), encoding='utf-8')

    print(f"Wrote {md_path} and {json_path}")

if __name__ == '__main__':
    main()
