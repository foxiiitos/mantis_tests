from suds.client import Client
from suds import WebFault
from model.project import Project


class SoapHelper:

    def __init__(self, app):
        self.app = app

    def get_client(self):
        wsdl = self.app.base_url + "api/soap/mantisconnect.php?wsdl"
        return Client(wsdl, timeout=10)

    def can_login(self, username, password):
        client = self.get_client()

        try:
            user = client.service.mc_login(username, password)
        except WebFault as error:
            if error.fault.faultstring == "Access denied":
                return False
            raise

        return user.account_data.name == username

    def get_project_list(self):
        client = self.get_client()
        admin = self.app.webadmin

        result = client.service.mc_projects_get_user_accessible(
            admin["username"], admin["password"]
        )

        projects = []

        for item in result or []:
            project = Project(
                name=item.name,
                description=getattr(item, "description", "") or ""
            )
            projects.append(project)

        return projects