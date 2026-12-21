# Grok playbook: what worked and what didn't

Collected on 2026-12-13 from every Grok job so far: Warcraft reels (Medivh, Sylvanas, Light's Hope and others), Minecraft mc01 and mc02, and the Diablo character sheets.
Purpose: the first prompt is already right, so we don't spend generations on redos.
`build/gen/make_pack.py` applies the main rules automatically and warns about the rest.

---

## 1. Style: paper first
| Rule | Why |
|---|---|
| Describe everything as **folded and cut paper and card**: paper fibres, creases, glued seams, uneven hand-cut edges, crumpled-paper clouds and smoke, tissue paper and vellum for glowing things. | Without this, Grok drifts to plastic CGI. |
| **Never** write: `low-poly`, `render`, `3D`, `studio`, `figurine on grey background`. | Light's Hope #49 came out as low-poly 3D, not paper. The owner said to keep the paper concept. |
| Always add the anti-CGI line: `NOT a 3D render: no glossy plastic CGI, no video-game screenshot look, no photorealism, no anime`. | |
| Draw character sheets **on a wooden craft table** (scissors, glue jar, scraps, lamp light), not on a grey background. | The Lilith sheet (`brand/refs/diablo_lilith_sheet.jpg`) is the model. |
| Scraps and the desk are allowed only on sheets and in the "artist's desk" format. Frames always end with `The scene fills the whole frame edge to edge: NO border, NO paper frame, NO torn paper along any edge`. | |

## 2. Characters and the number of figures
| Problem we saw | How we write it now |
|---|---|
| Extra figures in the frame (mc01: 01 and 05; mc02: 02 showed two Herobrines on the monitor) | In every frame name **who is in it and how many**: `ONLY ONE character in the frame … No other figures.` or `He is ALONE in the frame`. |
| A figure on a **screen, painting or poster** is copied from the attached sheet at full size | For "screen" shots, **don't attach** the character sheet. Write `the screen shows exactly ONE tiny distant figure, the size of a fingernail`. |
| A monster gets eyes or glowing slits (mc01 Warden) | Write explicitly: `completely EYELESS smooth face, no eyes, no glowing slits or lights on the face`. |
| "Sensor" came out as electronics with wires | Describe **shape and material**, not the function, and rule out modern details: `flat dark-teal paper block with four glowing tissue-paper tendrils, no wires, no cables, no electronic devices`. |
| The character changes between frames | Repeat the **full description** in every frame (don't write "same as before") **and** attach the sheet. |

## 3. Camera and geography
- One `GEOGRAPHY` line in every prompt: who is on screen-LEFT or screen-RIGHT and where they look. Keep the 180° rule.
- A speaking character never looks into the camera: use three-quarter view or over-the-shoulder.
- If Grok mixed up the sides, a mirrored copy of the image is a valid fix.
- Format: `TALL VERTICAL 9:16 portrait frame; the main subject is large in the frame`. Grok returns 1008×1792 (good). Sheets are 16:9 (1792×1008).

## 4. Video (Grok Imagine)
| Problem | Rule |
|---|---|
| By default, clips came out 384×736 and blurry (mc01) | **HD 720p only (720×1280).** Chrome checks the size before uploading. |
| A face "melts" on a turn (mc01 03 and 08b; mc02 08b: the player's face) | **The camera does the moving, the character moves only a little.** No fast head turns, no turns toward the camera. Risky shots (faces, hands) get 2 takes (`NNb`). |
| A hand or object leaves the frame and the figure floats (mc02 06, scissors) | Write `the hand and the scissors stay in frame for the whole clip`. |
| A new figure appears near the end (mc01 06 at 5.5 s) | `the background stays empty, no new characters appear`. I trim the clip at assembly. |
| Clip is 6 s, but the voice for a scene runs 8+ s (mc02 02 was slowed to ×1.47) | **Script rule: no more than ~7 s of voice per scene** (about 100 RU / 110 EN characters). Split a longer line across 2 frames. |
| Background creatures in a wide shot (mc01 05) | I fix it by cropping at assembly, but the prompt for the image itself should say `no other creatures`. |

Base tail for every video prompt (make_pack adds it):
`Keep the paper-craft diorama look and every character exactly as in the image (no morphing, no new characters, paper texture stays visible). The camera does most of the moving; characters move only slightly; no fast head turns, faces stay the same; hands and objects stay in frame for the whole clip; the background stays empty. Smooth cinematic motion, sharp focus, no flicker, no music, no subtitles, no text.`

## 5. How Chrome works with Grok
- **One generation at a time.** The "too many in progress" error happened because Grok's own Haru agent was working in parallel. Only Claude in Chrome works; Haru is not used.
- Every file is named with the job prefix (`mc02_scene_03.jpg`), so files from different jobs don't get mixed up in Downloads.
- Upload goes through github.com to the `transfer/<job>` branch, folder `incoming/transfer/<job>/`, together with `SHA256SUMS`. Images first, then videos.
- Daily Grok limit: upload what is done, write what is left, continue tomorrow.

## 6. My checks after delivery (in this order)
1. Checksums, sizes (images 1008×1792, video 720×1280).
2. Contact sheet of all frames: paper texture, number of figures, eyes, borders, text, geography, lore.
3. Each clip at 1 frame per second: morphs, extra figures, hands and objects. Take b, a trim or a crop instead of a redo whenever possible.

## 7. Lessons of 19.12.2026 (gnome tales season 1: 95 launches, 92 clips, 3 FAIL)
- First-try pass rate from accepted stills with a "camera moves, figures barely move" prompt: 89 of 92. Keep that prompt skeleton.
- Grok keeps the source aspect (2:3 gave 768×1152) whatever is chosen in the menu. Draw stills in the delivery aspect or plan the crop.
- All three FAILs were face or head morphs on a push-in: a paper face turned human with teeth, a hood grew ears, a second face appeared inside a glowing chest. For a paper-faced character write "her face stays flat dark paper, no teeth, no skin" and avoid "push-in toward her face" when the face is already large in the still.
- When the still shows an open book and the camera moves toward it, Grok writes text lines on the pages. Add: "the book pages stay blank the whole time, no lines, no writing; the camera never tilts down to the book".
- A prop attached to a character (the fox's eraser tail) can stretch or detach. Name it: "stays attached, stays short".
- A clip is 6 s. A line longer than 6.5 s needs a second take or a second still planned at the prompt stage, not a slow-down in the edit.
- QA note per clip must say up to which second the clip is good: that number goes straight into the edit plan.

## 8. Lessons of 20.12.2026 (Paper Worlds «Secrets of Nature»: 120 clips, about 136 launches, 13 FAIL)
- First-try pass was about 89 % again (107 of 120). Animals from paper stills stayed paper: no fur or plastic in any clip.
- Cutaway and diagram stills fail most (rumen, termite gut, manatee lungs): Grok keeps "animating" the contents until they turn into something else. Write "the shapes inside do not change form, only drift slightly; camera move only" and plan to use the first 3 s.
- Counted objects drift: 4 cubes became 3, 3 bubbles became 10, eggs appeared under a penguin, a second cow walked in. State the number and add "the count stays the same for the whole shot; nothing new enters the frame".
- A flat or short body part goes thin and pointed when it moves (manatee paddle tail, three FAILs in one video). Name the part and its shape in the motion text: "broad rounded paddle tail keeps its shape".
- Direction of travel must be written as body mechanics, not as a goal. "Rolls its ball away" gave a beetle walking head first; "walks backward, hind legs on the ball, head pointing away from the ball" worked on the retry.
- Background animals wander toward the subject after about 3 s (rival beetles, hippos, giraffes merging). Add "background animals stay where they are".
- An action that needs a prop to change place (bird puts the cap down, pushes a stick into the wall) mostly does not happen: the animal only leans. Do not build a line of narration on such an action; show the result in the still instead.
- A third attempt can work where the second repeated the fault, if the still is simple and the text asks for less motion ("stands in the centre and nudges the ball"). Ask for less, not for more detail.
- Some downloads fail though the clip exists: download again from the same chat before spending a launch.
