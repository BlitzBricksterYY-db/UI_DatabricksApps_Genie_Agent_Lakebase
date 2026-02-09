# Optimize the autocomplete functionality and fix a few issues in UI

In the file
- DatabricksChatbot.py

## Current issues, 
1. click the button "Clear" in the UI, it does not clear the input box. - please fix this.
2. the autocomplete suggestions are not poping up after I input a few characters, until I click on somewhere else in the app so this moves the cursor away from the input boxor tap the keyboard "tab", then the suggestions are shown. - fix this behavior.
3. implement the debounce in the callback, so that the callback is not triggered until the user stops typing for a few milliseconds.
4. make sure returned matches are ranked by the similarity score from high to low.

