---
name: chatgpt-image
description: Get or make images - ALWAYS use this on your own, without being asked or named, whenever any task needs a raster image (icon, item/pet/egg/currency art, UI art, card art, logo, banner, thumbnail, texture, sprite, background, decal, game/map art) or an edit of one - including mid-task while building a UI, widget, shop, HUD, material or map. Do not draw such art with Python/PIL/SVG code or ship placeholders instead; code drawing is only for flat shapes (boxes, strokes, gradients, masks). When the user asks for Fortnite icons/assets it takes them from fortnite.gg/assets; otherwise it asks ChatGPT (chatgpt.com in the user's signed-in browser via Claude in Chrome, no API key), reviews every result and edits it until it is good. Also triggers on "make/generate an image", "اعمل صورة", "ارسم", "صورة", "ايقونة".
---

# Images via the user's ChatGPT account

Claude writes the prompt, ChatGPT (on chatgpt.com, signed in as the user) draws it, and Claude saves the file.
No API key: it uses the user's ChatGPT plan and its image limits.

The user asking for an image is their approval to send the prompt to ChatGPT and save the result. Don't do anything else on their ChatGPT account: no settings, no deleting chats, no upgrades or purchases.

## Steps

0. **fortnite.gg/assets: only when the user asked for Fortnite icons or assets.** Do this step only when the
   user's request says the images/icons should be from Fortnite or look like Fortnite's own, for example
   "Fortnite icons", "from fortnite.gg", "the real Fortnite V-Bucks / weapon / reboot icon", "ايكونات من
   فورتنايت". That wish carries over to the rest of that task. Without such a request, skip to step 1 and use
   ChatGPT; don't search fortnite.gg on your own. When it applies, the typical fits are:
   - icons, emblems, item and weapon icons
   - currency (V-Bucks), rarity art, game symbols (reboot, elimination, crown)
   - anything the request names that exists in Fortnite
   - **Search:** `https://fortnite.gg/assets?infinite&search=<words>&page=1` returns JSON items `{id, icon, file}`.
     Open the page `https://fortnite.gg/assets?search=<words>` to see the thumbnails. Try 2-3 English search words.
   - **Compare** the best 1-3 hits with the request: subject, style (does it match the UI or art around it), angle,
     resolution, background (transparent?).
     - Pick fortnite.gg when a hit is the requested thing, or clearly closer to it than a generated image would be.
     - Pick ChatGPT when nothing fits, the style must match custom art, or the request is something original.
   - **Tell the user in one line** what you found and which way you'll go. Downloading a fortnite.gg file needs
     their OK (name the file and size).
     - Full-size file: `https://fnggcdn.com/assets/<file>.png`.
     - Save it into the project like step 6, then check it like step 7.
   - **If a hit is close but not exact** (wrong colour, needs mirroring, extra parts, wrong background): edit it
     with ChatGPT. Upload it as in step 3 and describe only the change. Simple changes (mirror, crop, recolour,
     resize) can be done locally with Pillow instead.
   - If nothing on fortnite.gg fits even though the user wanted Fortnite icons, say so and make it with ChatGPT
     in the Fortnite icon style (bold shapes, clean outline, Fortnite rarity colours).

1. **Load the browser tools** with one ToolSearch call (also read the `anthropic-skills:chrome-browser` skill first if it hasn't been loaded this session):
   `select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__find,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__file_upload,mcp__claude-in-chrome__javascript_tool`
   **Use the browser where the user installed the Claude in Chrome extension** (Chrome, Brave or another Chromium browser) and is signed in to ChatGPT. Call `list_connected_browsers`: if one is listed, `select_browser` it (if several, ask which). If none is listed, call `switch_browser` and ask the user to click "Connect" in their browser. If it still can't connect, ask the user before falling back to the built-in browser (`mcp__Claude_Browser__*`).

2. **Open a new tab** at `https://chatgpt.com/` (one new chat per image job, so old chats don't mix in). If it shows a sign-in page, stop and ask the user to sign in themselves. Never type their password.

3. **Write the prompt** in English and make it specific: subject, style, composition, colors, lighting, view/camera angle, aspect ratio (square / wide 3:2 / tall 2:3), and any text in quotes. Start it with `Generate an image:` so ChatGPT draws instead of chatting. For game assets or icons, add "transparent background" if needed.
   - **To edit an existing image:** first attach it with `file_upload` on the composer's file input (find it with `find` "file input" / `input[type=file]`), then write what should change.

4. **Send it:** click the message box (`find` "prompt" / `#prompt-textarea`), type the prompt, press Enter.

5. **Wait for the image.** It usually takes 30-120 s. Wait about 10 s at a time and check with a screenshot or this JS until the image is there and the progress text/spinner is gone:
   ```js
   [...document.querySelectorAll('main img')].filter(i => i.naturalWidth >= 512 && !i.closest('[data-message-author-role="user"]')).map(i => i.src).slice(-4)
   ```
   If ChatGPT asks a follow-up question instead of drawing, answer it briefly ("just generate it with your best choice"). If it says you've hit the image limit, stop and tell the user when it resets.

6. **Save the file:**
   **Never click ChatGPT's Download button.** It opens a Windows "Save as" dialog that Claude can't control. Downloads started from JavaScript are blocked silently too. Use the clipboard instead.
   The script lives in this skill's folder, `${CLAUDE_SKILL_DIR}`. If that path was not filled in, use the "Base directory for this skill" shown above (the skill is not always under `~/.claude/skills`).
   - Empty the clipboard: `python "${CLAUDE_SKILL_DIR}/scripts/save_clipboard_image.py" --clear`
   - Make sure the full-screen image viewer is closed (Escape), then `find` "Copy image" (the button under the generated image in the chat) and click it with `computer` `left_click` on its ref. It must be a real click, not JavaScript.
   - Save it into the project:
     `python "${CLAUDE_SKILL_DIR}/scripts/save_clipboard_image.py" --out "<project>/images/<descriptive-name>.png"`
   Save into the current project (e.g. `images/` or the assets folder), not a temp folder, unless the user says otherwise. This replaces whatever was on the user's clipboard.

7. **Review it critically and fix it if it isn't good.** Open the saved file with the Read tool. Zoom (crop with
   Pillow) on the details if needed. Check it against the request, not just "is there an image":
   - **Subject:** is it the right thing? Are counts, pose, angle and parts right? Is anything missing or extra?
   - **Style:** does it match the project's art and the UI it goes in (outline, shading, colours, cartoon vs real)?
   - **Text:** is every word spelled exactly? Any garbled letters?
   - **Technical:** transparent or plain background when needed, nothing cut off at the edges, centred, correct
     aspect ratio, no artifacts, smudges, watermark or extra borders.

   If anything is off, **edit the image instead of starting over**:
   - Reply in the same chat with ONE precise change list, for example "keep everything, but: remove the second
     coin, make the outline thicker and black, background fully transparent". Attach the current image with
     `file_upload` if ChatGPT seems to lose track of it.
   - Save the new version, then review it again.
   - Use Pillow locally for exact, mechanical fixes (crop, resize, mirror, remove a flat background, recolour).
     It is more precise than a regenerate.

   Up to 3 edit rounds on your own. After that, show the user the best version and what is still wrong, and ask
   how to continue. Keep earlier versions (`name_v1.png`, `name_v2.png`, ...) until one is approved, then tell the
   user which one is final.

8. Tell the user the file path(s). Leave the ChatGPT tab open unless they ask you to close it.

## Tips

- For several images, send one prompt per image in the same chat and save each one before you send the next.
- ChatGPT may refuse some requests (real people, logos of real brands, copyrighted characters). Rephrase within the rules; don't try to get around the policy.
- If "Copy image" can't be found, take a fresh screenshot, hover the image so its toolbar shows, and look again. With several images in the chat, click the Copy button under the newest one.
- If the script reports no image, click "Copy image" again and rerun it. It saves as `.bmp` only if the clipboard has no PNG.
