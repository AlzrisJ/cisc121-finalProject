""""TA Grading Queue. 
A gradio app that keeps assignment submissions ordred bt submission time (earliest first). 
Each button click adds a random submission, re-sorts the queue with merge sort, and 
animates the cards moving into their new places. 
""" 

import random
import time
import os
from datetime import datetime, timedelta

import gradio as gr

ROW = 74 #Used for the slide distance


def count(items): #Returns the number of current items 
    total = 0
    for _ in items:
        total += 1
    return total


def toNumber(text):
     """Coverts a string of digits to an integer, assumes the text holds only the characters 0-9. Signs
     spaces and other characters are not handled, i.e in this context it is used to turn the submitted time to integers 
     in order for it to become comparable"""
    
    number = 0
    for ch in text:
        value = 0
        for digit in "0123456789":
            if digit == ch:
                break
            value += 1
        number = number * 10 + value
    return number


def positions(order):
    """Map each record's uid to its place in the queue."""
    result = {}
    i = 0
    for r in order:
        result[r["uid"]] = i
        i += 1
    return result


def newRecord(uid):
    """Creates a fake submission from some time within the last three days
    the id is unique within the queue. The student id is also randomized with repeats""" 
    sid = f"S{random.randint(1000, 9999)}"
    when = datetime.now() - timedelta(minutes=random.randint(0, 3 * 24 * 60))
    return {"uid": uid, "id": sid, "submitted_at": when.strftime("%Y-%m-%d %H:%M"), "file": f"{sid}_assignment.pdf"}


def merge(left, right):
    """Combines two sorted lists of records into one sorted list""" 
    result, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i]["submitted_at"] <= right[j]["submitted_at"]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    return result + left[i:] + right[j:]


def merge_sort(queue, snapshot, steps, start=0):
    """sort the queue by submission time and records each visible change.
    queue    -- the slice of records being sorted
    snapshot -- a copy of the whole queue, updated as slices get merged
    steps    -- list that collects (order, lo, hi) frames for the animation
    start    -- where this slice begins within the whole queue
    """
    
    if len(queue) <= 1:
        return queue
    mid = len(queue) // 2
    left = merge_sort(queue[:mid], snapshot, steps, start)
    right = merge_sort(queue[mid:], snapshot, steps, start + mid)
    result = merge(left, right)

    # record this step for the animation
    end = start + len(queue)
    if result != snapshot[start:end]:
        snapshot[start:end] = result
        steps.append((snapshot[:], start, end))
    return result


def prettyTime(t):
    """Turns the date into a neater version from "2026-12-08 19:19" into "Dec 08, 19:19" for a better and cleaner ui"""
    return datetime.strptime(t, "%Y-%m-%d %H:%M").strftime("%b %d, %H:%M")


def show(order, before=None, lo=0, hi=0, newUid=None):
    """Draw the queue. Cards that changed position slide in from their old spot.
 
    order  -- records in the order to display
    before -- uid -> previous position, used to work out which cards moved
    lo, hi -- range of positions being merged (hi not included), highlighted
    newUid -- uid of a just-arrived record, which gets a pop-in effect
    """
    cards = ""
    i = 0
    for r in order:
        cls = "card"
        style = ""
        if r["uid"] == newUid:
            cls += " new"
        elif before and r["uid"] in before and before[r["uid"]] != i:
            dy = (before[r["uid"]] - i) * ROW
            cls += " moved up" if dy > 0 else " moved down"  # up = the card jumping ahead, down = cards it passes
            style = f"--dy:{dy}px;"
        if lo <= i < hi:
            cls += " active"
        if i == 0:
            cls += " first"
        badge = "<span class='badge'>NEXT UP</span>" if i == 0 else ""
        cards += (f"<div class='{cls}' style='{style}'>"
                  f"<div class='rank'>{i + 1}</div>"
                  f"<div class='avatar'>{r['id'][1:3]}</div>"
                  f"<div class='info'><div class='sid'>{r['id']}</div><div class='file'>{r['file']}</div></div>"
                  f"{badge}<div class='when'>{prettyTime(r['submitted_at'])}</div></div>")
        i += 1
    return f"<div class='queue'>{cards}</div>" if cards else "<div class='empty'>No submissions yet. Hit the button!</div>"


def addSubmission(queue):
    """Buttom handler : adds a submission, then it animates the sort. 
    A generator where it displays a queue state and status text for a better ui and interpretation of the merge sort""" 
    
    record = newRecord(count(queue) + 1)
    unsorted = queue + [record]
    yield queue, show(unsorted, newUid=record["uid"]), f"New submission from {record['id']} arrived"
    time.sleep(0.8)

    steps = []
    result = merge_sort(unsorted, unsorted[:], steps)
    before = positions(unsorted)
    for order, lo, hi in steps:
        yield result, show(order, before, lo, hi), f"Merging positions {lo + 1} to {hi}"
        before = positions(order)
        time.sleep(1.4)
    yield result, show(result), "Sorted: earliest submission first"

# Styling for the page, cards and animations
CSS = """
html, body {
  min-height: 100vh; margin: 0;
  background: radial-gradient(1200px 600px at 15% -10%, #4c1d95 0%, transparent 60%),
              radial-gradient(900px 500px at 100% 0%, #0e7490 0%, transparent 55%),
              #0b1020 !important;
  background-attachment: fixed !important;
  color: #e5e7eb;
}
gradio-app, .gradio-container, .gradio-container .main, .gradio-container .wrap { background: transparent !important; }
.gradio-container { max-width: 760px !important; margin: 0 auto !important; }
footer { display: none !important; }

/* centered header */
.hero { text-align: center; padding: 28px 0 8px; }
.hero h1 { margin: 0; font-size: 2.6rem; font-weight: 800; letter-spacing: -0.03em;
  background: linear-gradient(90deg, #a78bfa, #22d3ee, #f472b6, #a78bfa); background-size: 300% 100%;
  -webkit-background-clip: text; background-clip: text; color: transparent;
  animation: shine 6s linear infinite; }
.hero p { margin: 10px auto 0; max-width: 520px; color: #a5b4fc; opacity: .85; font-size: 1.05rem; }
@keyframes shine { to { background-position: 300% 0; } }

/* button */
#addbtn { display: block; margin: 8px auto 4px; width: 100%; border: 0; border-radius: 14px; height: 52px;
  font-size: 1.1rem; font-weight: 700; color: #fff;
  background: linear-gradient(90deg, #7c3aed, #06b6d4); box-shadow: 0 8px 28px rgba(124,58,237,.45);
  transition: transform .15s, box-shadow .15s; }
#addbtn:hover:not([disabled]) { transform: translateY(-2px) scale(1.01); box-shadow: 0 12px 34px rgba(6,182,212,.5); }
#addbtn:active { transform: scale(.98); }

/* status pill */
#status { text-align: center; }
#status p { display: inline-block; margin: 6px 0; padding: 7px 18px; border-radius: 999px;
  background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.14);
  color: #c4b5fd; font-weight: 600; font-size: .92rem; }
#status p:empty { display: none; }

/* cards */
.queue { display: flex; flex-direction: column; gap: 10px; padding: 8px 44px 30px 12px; }  /* right room for the side-step */
.card { height: 64px; box-sizing: border-box; display: flex; align-items: center; gap: 14px; padding: 0 16px;
  border-radius: 16px; position: relative;
  background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.12);
  backdrop-filter: blur(8px); box-shadow: 0 4px 16px rgba(0,0,0,.25); }
.card.first { border-color: #22d3ee; box-shadow: 0 0 0 1px #22d3ee, 0 0 24px rgba(34,211,238,.35); }
.card.active { background: rgba(124,58,237,.22); border-color: #a78bfa; }
.card.moved { z-index: 2; border-color: #f472b6; box-shadow: 0 0 26px rgba(244,114,182,.5); }
.card.moved.up { z-index: 4; animation: swing 1.2s ease-in-out both; }
.card.moved.down { animation: drop 1.2s ease-in-out both; }
.card.new { animation: pop .7s cubic-bezier(.3,1.5,.5,1) both; z-index: 3;
  background: rgba(16,185,129,.22); border-color: #34d399; box-shadow: 0 0 28px rgba(52,211,153,.55); }
/* up-mover: step out to the right, rise to its new row, then slide back in */
@keyframes swing {
  0%   { transform: translate(0, var(--dy)); }
  25%  { transform: translate(30px, var(--dy)) scale(1.03) rotate(1deg); }
  75%  { transform: translate(30px, 0) scale(1.03) rotate(1deg); }
  100% { transform: none; }
}
/* cards it passes wait a moment, then slide down one spot */
@keyframes drop {
  0%, 25% { transform: translateY(var(--dy)); }
  75%, 100% { transform: none; }
}
@keyframes pop { 0% { transform: scale(.7); opacity: 0; } 100% { transform: scale(1); opacity: 1; } }

.rank { width: 26px; text-align: center; font-weight: 800; font-size: 1.1rem; color: rgba(255,255,255,.4); }
.card.first .rank { color: #22d3ee; }
.avatar { width: 40px; height: 40px; border-radius: 50%; display: grid; place-items: center;
  font-weight: 800; font-size: .85rem; color: #fff; background: linear-gradient(135deg, #7c3aed, #ec4899);
  box-shadow: 0 0 14px rgba(236,72,153,.4); }
.info { flex: 1; min-width: 0; }
.sid { font-weight: 700; font-size: 1.02rem; color: #fff; }
.file { font-family: ui-monospace, Menlo, monospace; font-size: .78rem; color: #94a3b8;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.when { padding: 5px 12px; border-radius: 999px; font-size: .85rem; font-weight: 600; color: #e0e7ff;
  background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.14); white-space: nowrap; }
.badge { font-size: .65rem; font-weight: 800; letter-spacing: .08em; color: #0b1020; padding: 4px 9px;
  border-radius: 999px; background: linear-gradient(90deg, #22d3ee, #a78bfa); }
.empty { text-align: center; padding: 46px; color: #94a3b8; border: 2px dashed rgba(255,255,255,.18); border-radius: 16px; }

@media (max-width: 520px) { .hero h1 { font-size: 2rem; } .file, .badge { display: none; } }
"""


#Build the page : header, button, status line and the queue itself 
with gr.Blocks(title="TA Grading Queue") as demo:
    queue = gr.State([])
    gr.HTML("<div class='hero'><h1>TA Grading Queue</h1>"
            "<p>Submissions stay ordered by submission time, earliest first. "
            "Watch merge sort re-order the queue every time a new one arrives.</p></div>")
    button = gr.Button("Add submission", elem_id="addbtn")
    status = gr.Markdown(elem_id="status")
    display = gr.HTML(show([]))
    button.click(addSubmission, queue, [queue, display, status], show_progress="hidden")

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0", #To accept connections from other machines, needed when hosted 
        #Use the host's PORT if it is set, otherwise Gradio 's port of 7860 is used 
        server_port=toNumber(os.environ["PORT"]) if "PORT" in os.environ else 7860,
        css=CSS,
    )
