# Lesson 4.7: A screen for everybody

*Reading: 10 minutes. You need: lesson 4.6.*

In the packing hall of Bhiwandi there is a screen on the wall. Imran looks at it from six metres away. Red means late, green means good. He has asked Arjun three times this week, "Which ones are late?" At some point he says it: he cannot tell red from green.

About one man in twelve has this. In a hall with sixty people there are several. Nobody tells you.

## Colour is never alone

This is our list of orders, seen with the eyes of a person with green blindness:

![The same page with green blindness](../images/screen-colourblind.jpg)

Our green has become brown. Look at the status: you can still read everything, because **the word** carries the meaning, and the colour only helps to find it. The orange boxes on the first page carry the words *needs attention*.

You can see this yourself in Chrome: F12, three dots, *More tools → Rendering → Emulate vision deficiencies*.

## Without a mouse

Put your mouse into a drawer and use the page with Tab, Enter and Escape. You do not only help people who cannot use a mouse. Arjun is faster that way too.

- Can you reach everything? A `<div onClick>` cannot be reached. A `<button>` can, for free.
- Do you see where you are? Never remove the frame around the active element without a better one.
- Does Escape close the window, and does the Tab key stay inside it? The HTML element `<dialog>` does both. We wrote no line for it.

**Rule: take the right HTML element first.** `button`, `a`, `label`, `table`, `dialog`, `nav`. They bring twenty years of work with them.

## For ears

Blind people let a program read the page aloud. It reads the HTML, not the picture:

- `<label>` belongs to each box. Grey text **inside** the box is not a label. It disappears while you type.
- A button with only an ✕ needs a name: `aria-label="Close"`.
- Messages that appear by themselves need `role="alert"`, or nobody hears them.
- `aria-live="polite"` on the feed means: read new things aloud when there is a pause, not in the middle of a sentence.

## Contrast and size

Light grey on white looks elegant on your new screen and is invisible in a bright hall. Between text and background you need a contrast of at least **4.5 to 1**. The tools of the browser show the number when you click on a colour.

And make it bigger: press Ctrl and + until 200%. Does the page still work? Many people over fifty do this every day.

## Why this is your job

In many countries it is a law for shops, banks and offices. In a tender from a big customer the question will come: "Is it accessible according to WCAG 2.2 AA?" That is the usual standard. But the better reason is Imran.

It is cheap if you do it from the first day, and expensive if you add it after a year.

## Try it

Ten minutes, with your own page:

1. No mouse: sign in, find an order, start picking, close it.
2. Zoom to 200%.
3. Switch on *Emulate vision deficiencies: achromatopsia* (no colours at all).
4. In Chrome, F12, tab *Lighthouse*, run *Accessibility*.

Write down everything that did not work.

## What goes wrong

- **100 points in the tool, so we are done.** Tools find perhaps a third of the problems. They cannot know if your words make sense.
- **`aria` everywhere.** A wrong `aria-label` is worse than none. First the right element, then `aria` where something is missing.
- **Icons without words.** You know what the little truck means, because you have built it.

## Remember

- Never colour alone. A word or a form must say the same.
- The right HTML element gives you keyboard and screen reader for free.
- Try it yourself: without a mouse, at 200%, without colours.

## Check yourself

**1. Why is `<div onClick={...}>` a bad button?**

<details>
<summary>Answer</summary>

You cannot reach it with the Tab key, Enter does nothing, and a screen reader does not say that it can be pressed. `<button>` does all that by itself.

</details>

**2. A chart uses green, yellow and red lines without names. What do you change?**

<details>
<summary>Answer</summary>

Write the name at the end of each line, and use colours that differ in brightness too. Then colour is only an extra help.

</details>

**3. The customer says: "We have no blind employees." What do you answer?**

<details>
<summary>Answer</summary>

Perhaps not today. But there are people with weak eyes, a broken arm, a bright hall or a bad screen. And most of it costs nothing if we do it now.

</details>

Next: [Lesson 4.8, A robot that clicks](08-a-robot-that-clicks.md)
