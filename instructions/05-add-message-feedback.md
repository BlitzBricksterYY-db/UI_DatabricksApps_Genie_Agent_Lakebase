according to this API doc: https://docs.databricks.com/api/azure/workspace/genie/sendmessagefeedback, I want to add specific buttons in the UI after Genie returns responses, specifically three buttons
1. thumb up icon, connect to {"rating": "POSITIVE"} of request body rating field.
2. thumb down icon, connect to {"rating": "NEGATIVE"}.
3. "Request review" icon, connect to {"rating": "NONE"}. Additionally, after user click it, show a text input box with hint inside "Add a comment for the space manager (optional)" and with two dummy buttons below the box:
    a. "Cancel", for now do no operation after user click it
    b. "Send for review", for now do no operation after user click it
4. For all three buttons, after user click it, call the API to send the feedback.
5. Highlight the button that user click, for example, if user click the thumb up button, the button will be highlighted.
6. If users click the button again, change the rating field to "NONE", and unhighlight the button.
7. When user click the "Cancel" button, close the text input box.
8. When user click the "Send for review" button, close the text input box, and send nothing to the API (dummy operation).



