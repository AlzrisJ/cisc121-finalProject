# cisc121-finalProject
CISC 121 - PROJECT

# Algorithm Name
Flashy TA Grading Using Merge Sort 

## Demo video/gif/screenshot of test
https://github.com/user-attachments/assets/6d8118d6-6d3d-45a5-9e89-ead8bbe92aec



## Problem Breakdown & Computational Thinking

(You can add a flowchart and write the four pillars of computational thinking briefly in bullets)
Flowchart 
<img width="820" height="1204" alt="image" src="https://github.com/user-attachments/assets/257ead41-1e20-4f99-beb6-41e44484ca9c" />

The Four Pillars Of Computational Thinking: 

1. Decomposition (breaking a problem into smaller parts)
   - Creating a submission : new record
   - Sorting the queue : using merge_sort and merge

2. Pattern Recognition (Spot what it repeats)
   - Every submission has the same fields, so a function can be used to create them all in one loop
   - Sorting a big list is the same task as sorting two smaller ones and combining them thats why merge_sort is called

3. Abstraction (keep what matters and hide the rest)
   - A submission is reduced to few details. The PDF's contents and the student's name don't affect the order so they're left out
4. Algorithm Design (write clear steps to solve it)
   1. A new submission joins the end of the queue
   2. Split the queue in half until each piece has one item
   3. Merge the pieces back , taking hte earlier time first
   4. Record each merge that changes the order
   5. Replay those steps as an animation
  
  
## Steps to Run
1. Make sure Python 3.10 or newer is installed 
2. Download or clone this repository and open a terminal in the project folder.
3. Install pip3 install -r requirements.txt
4. Start the app: python3 main.py
5. Open the address shown in the terminal in your browser.
6. Click **Add submission** to add a record and watch merge sort re-order the queue.

## Render Link
https://cisc121-finalproject.onrender.com/
## Author & AI Acknowledgment


**Author:** [Aleck Jacildo], [Student ID : 20572757], [Course : CISC 121], [Term 1]

**Project:** TA Grading Queue Organizer. A Gradio app that keeps a queue of
submissions ordered by submission time (earliest first) using merge sort, and
animates each re-ordering step.

**AI assistance:** I used Claude (Anthropic) as a tool while building this project.

- **My own work:** choosing the problem and the merge sort approach, the original
  merge sort implementation, the data structure for submission records, and
  testing that the queue stays correctly ordered.
- **AI-assisted:** redesigning the user interface (styling and layout), creating
  the card animations, adapting the merge sort to record each merge step so it
  could be animated, and guidance on deploying the app to Render.

I reviewed, tested and understand the code submitted. Any errors are my own.
