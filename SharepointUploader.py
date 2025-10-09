from office365.sharepoint.client_context import ClientContext
from office365.runtime.auth.authentication_context import AuthenticationContext

site_url = "-----"
ctx_auth = AuthenticationContext(site_url)
if ctx_auth.acquire_token_for_user("----"):
    ctx = ClientContext(site_url, ctx_auth)
    target_folder = ctx.web.get_folder_by_server_relative_url("Truck Support/2025 SOD/Historical Data Analysis/HistoricalDataGraphing/Downloadable Script Package")
    with open("testupload.txt", "rb") as content_file:
        file_content = content_file.read()
    name = "testupload.txt"
    target_folder.upload_file(name, file_content).execute_query()
    print("Upload complete")
