# Local Deployment of a Databricks App

with files in the folder including
- app.py
- app.yaml
- DatabricksChatbot.py
- genie_api_utils.py

It is a Databricks app used the framework of Dash and should connects to Genie Space on Databricks (using the env variables from app.yaml). Please deploy the app locally.

Package management and python version are already taken care by me as in the folder ".venv". You dont have to worry about this unless there are missing packages or package version conflicts. In those cases, please change the requirements.txt and update .venv accordingly.

The app should be accessible at `http://localhost:8000`.

Please test the app and make sure it is working as expected.