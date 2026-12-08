import random
import time
import os 
from datetime import datetime, timedelta
 
import gradio as gr
 
ROW = 50  # card height + gap in px, used for the slide distance
 
 
def newRecord(uid):
    sid = f"S{random.randint(1000, 9999)}"
    when = datetime.now() - timedelta(minutes=random.randint(0, 3 * 24 * 60))
    return {"uid": uid, "id": sid, "time": when.strftime("%Y-%m-%d %H:%M"), "file": f"{sid}_assignment.pdf"}
 
 
def mergeSort(items, steps):
    """Sort by time (earliest first). Saves a snapshot to `steps` after each merge that changes the order."""
    arr = items[:]
 
    def split(lo, hi):
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        split(lo, mid)
        split(mid, hi)
        left, right, merged = arr[lo:mid], arr[mid:hi], []
        while left and right:
            merged.append(left.pop(0) if left[0]["time"] <= right[0]["time"] else right.pop(0))
        merged += left + right
        if merged != arr[lo:hi]:
            arr[lo:hi] = merged
            steps.append((arr[:], lo, hi))
 
    split(0, len(arr))
    return arr
 
 
def show(order, before=None, lo=0, hi=0):
    """Draw the queue. Cards that changed position slide in from their old spot."""
    cards = ""
    for i, r in enumerate(order):
        style = ""
        if before and r["uid"] in before and before[r["uid"]] != i:
            style = f"animation: slide .6s ease both; --dy:{(before[r['uid']] - i) * ROW}px;"
        bg = "#eef2ff" if lo <= i < hi else "#fff"
        cards += (f"<div class='card' style='background:{bg};{style}'>"
                  f"<b>{i + 1}</b><span>{r['id']}</span><span class='f'>{r['file']}</span>"
                  f"<span>{r['time']}</span></div>")
    return cards or "<p>Queue is empty.</p>"
 
 
def addSubmission(queue):
    record = newRecord(max([r["uid"] for r in queue], default=0) + 1)
    unsorted = queue + [record]
    yield queue, show(unsorted), "New submission added at the end..."
    time.sleep(0.7)
 
    steps = []
    result = mergeSort(unsorted, steps)
    before = {r["uid"]: i for i, r in enumerate(unsorted)}
    for order, lo, hi in steps:
        yield result, show(order, before, lo, hi), f"Merging positions {lo + 1} to {hi}"
        before = {r["uid"]: i for i, r in enumerate(order)}
        time.sleep(0.7)
    yield result, show(result), "Sorted: earliest submission first"
 
 
CSS = """
.card { display:flex; gap:14px; align-items:center; height:42px; margin-bottom:8px; padding:0 14px;
        border:1px solid #ddd; border-radius:8px; }
.card .f { flex:1; color:#888; font-size:.85em; }
@keyframes slide { from { transform: translateY(var(--dy)); } to { transform: none; } }
"""
 
with gr.Blocks(title="TA Grading Queue") as demo:
    queue = gr.State([])
    gr.Markdown("# TA Grading Queue\nOrdered by submission time, earliest first.")
    button = gr.Button("Add submission", variant="primary")
    status = gr.Markdown()
    display = gr.HTML(show([]))
    button.click(addSubmission, queue, [queue, display, status], show_progress="hidden")
 
if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860)),
        css=CSS,
    )
 
