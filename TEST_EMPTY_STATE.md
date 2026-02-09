# Testing Empty State Sample Questions

## Quick Start Testing Guide

### 1. Start the Application

```bash
cd /Users/yang.yang/CursorProjects/cvs_POC_original_code
python app.py
```

### 2. Test Initial Load

**Expected Result:**
- App opens with empty chat
- Welcome message displays: "Welcome to GenAI Rebate Assistant"
- Animated sparkle icon (✨) appears at the top
- 5 random sample questions are shown as large buttons
- Each button has a comment icon and full question text

**What to Check:**
- ✅ Sparkle icon is animated (subtle pulse effect)
- ✅ Exactly 5 questions are displayed
- ✅ Questions are styled with CVS red border (#1976D2)
- ✅ Questions wrap properly if they're long
- ✅ "Try asking:" header with lightbulb icon is visible

### 3. Test Button Hover Effects

**Actions:**
- Hover your mouse over each sample question button

**Expected Result:**
- Button background changes to CVS red (#1976D2)
- Button text turns white
- Button elevates slightly (translateY effect)
- Shadow appears under the button
- Smooth transition animation (0.3s)

### 4. Test Button Click

**Actions:**
1. Click on any sample question button
2. Observe the chat behavior

**Expected Result:**
- Question appears in chat as a user message (blue bubble)
- Typing indicator appears ("Chatbot is thinking...")
- Assistant processes and responds to the question
- Sample questions disappear (replaced by conversation)

### 5. Test Clear Button

**Actions:**
1. Start a conversation (ask any question)
2. Wait for the assistant to respond
3. Click the "New Chat" button (🖊️ icon)
4. Observe the chat reset

**Expected Result:**
- Chat history is cleared
- Empty state reappears with welcome message
- 5 NEW random sample questions are displayed
- Questions are likely different from the initial set

### 6. Test Randomization

**Actions:**
1. Reload the browser page multiple times (Cmd+R or Ctrl+R)
2. Note which questions appear each time

**Expected Result:**
- Questions change on each reload
- 5 questions randomly sampled from pool of 10
- No errors in browser console
- Different combinations of questions shown

## Sample Questions Pool (10 Total)

The following questions are available for random sampling:

1. "What is the total claims count, earned rebate per claim, guarantee per claim, rebate credit per claim in 2024 and 2025?"

2. "Show the drugs, sum of claims count, earned rebate per claim, guarantee per claim, rebate credit per claim that earned rebate credits in 2025."

3. "Show the top clients in 2025 with the highest rebate exposure?"

4. "Show the top 10 new clients in 2025 with the highest rebate exposure?"

5. "Show the top 10 old clients in 2025 with the highest rebate exposure? Show the rebate exposure for these clients in 2024 as well."

6. "Show the earned gpo, rebate guarantee, rebate credits and total rebate exposure by channel for the top 10 new clients in 2025"

7. "Show the earned gpo, rebate guarantee, rebate credits and total rebate exposure by channel for the top 10 old clients in 2025"

8. "Show the top 10 drugs with the highest and lowest rebate exposure in 2024 and 2025 for (pick one client- COMMERCIAL VEHICLE GROUP). Show the earned rebate per claim, guarantee per claim, rebate credit per claim as well."

9. "Show the total claims count, earned rebate per claim, guarantee per claim, rebate credit per claim by channel for the top 5 clients with the highest rebate exposure in 2025 and 2024"

10. "Show the Dupixent claims share percentage in specialty channel for the top 10 clients with highest and lowest rebate exposure in 2025. Order the clients by the rebate exposure"

## Troubleshooting

### Issue: Empty state doesn't appear on load

**Solution:**
- Check browser console for errors
- Verify `chat-history-store` is initialized as None
- Ensure `_initialize_chat` callback is registered

### Issue: Same 5 questions always appear

**Solution:**
- Check that `random` module is imported
- Verify `random.sample()` is called in `_render_history()`
- Clear browser cache and reload

### Issue: Buttons don't trigger questions

**Solution:**
- Verify button ID format matches suggested questions pattern
- Check that `handle_suggested_question_click` callback is registered
- Look for JavaScript errors in browser console

### Issue: Hover effects don't work

**Solution:**
- Verify CSS is injected properly in `_inject_css()`
- Check that button class names match CSS selectors
- Try hard refresh (Cmd+Shift+R or Ctrl+Shift+R)

### Issue: Questions overlap or look bad

**Solution:**
- Check browser zoom level (should be 100%)
- Verify responsive styling is applied
- Test in different browser window sizes

## Success Criteria

✅ **Visual Design:**
- Welcome section is centered and attractive
- CVS brand colors are prominent
- Spacing and padding are comfortable
- Buttons are large and easy to click

✅ **Functionality:**
- Initial load shows 5 sample questions
- Clear button resets to empty state with new questions
- Button clicks start conversations correctly
- Hover effects work smoothly

✅ **User Experience:**
- Empty state is welcoming, not intimidating
- Questions are relevant and helpful
- Interactions feel responsive
- No lag or glitches

## Browser Console Check

Open browser DevTools (F12) and check for:
- No errors in Console tab
- `_render_history` called with empty array on load
- Button click events register properly
- No missing assets or 404 errors

## Performance Check

Monitor these metrics:
- Page load time: Should be fast (<2s)
- Animation smoothness: 60 FPS
- Button click response: Immediate
- Random sampling: Instant (<1ms)

---

## Need Help?

If you encounter issues:
1. Check the browser console for errors
2. Review `EMPTY_STATE_SAMPLE_QUESTIONS.md` for implementation details
3. Verify all changes were applied to `DatabricksChatbot.py`
4. Restart the app and clear browser cache

**Report Issues:**
- Note the browser and version
- Include console error messages
- Describe steps to reproduce
- Include screenshots if helpful
