from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from model.project import Project


class ProjectHelper:
    create_button = (
        By.CSS_SELECTOR,
        "form[action*='manage_proj_create_page.php'] [type='submit'], "
        "a[href$='manage_proj_create_page.php']"
    )
    project_links = (
        By.CSS_SELECTOR,
        "table tbody tr > td:first-child > a[href*='manage_proj_edit_page.php?project_id=']"
    )
    name_field = (By.ID, "project-name")
    description_field = (By.ID, "project-description")
    submit_button = (By.XPATH,
    "//form[.//input[@id='project-name']]//input[@type='submit']")
    delete_button = (
        By.CSS_SELECTOR,
        "[formaction$='manage_proj_delete.php'], "
        "form[action$='manage_proj_delete.php'] [type='submit']"
    )
    confirm_button = (
        By.XPATH,
        "//form[.//input[@name='_confirmed']]//*[@type='submit']"
    )

    def __init__(self, app):
        self.app = app
        self.wd = app.wd
        self.wait = WebDriverWait(self.wd, 10)

    def wait_for_projects_page(self):
        return self.wait.until(
            EC.element_to_be_clickable(self.create_button),
            "Нет кнопки создания проекта. Проверь права и запрос повторного входа."
        )

    def open_projects_page(self):
        self.wd.get(self.app.base_url + "manage_proj_page.php")
        return self.wait_for_projects_page()

    def get_project_list(self):
        self.open_projects_page()
        projects = []
        for link in self.wd.find_elements(*self.project_links):
            row = link.find_element(By.XPATH, "./ancestor::tr[1]")
            description = row.find_element(By.XPATH, "./td[last()]").text
            projects.append(Project(name=link.text.strip(), description=description.strip()))
        return projects

    def create(self, project):
        create_button = self.open_projects_page()
        create_button.click()
        self.wait.until(EC.element_to_be_clickable(self.name_field)).send_keys(project.name)
        self.wd.find_element(*self.description_field).send_keys(project.description)
        self.wait.until(EC.element_to_be_clickable(self.submit_button)).click()
        self.wait_for_projects_page()

    def delete(self, project):
        self.open_projects_page()
        links = [link for link in self.wd.find_elements(*self.project_links)
                 if link.text.strip() == project.name]
        if len(links) != 1:
            raise AssertionError(f"Ожидался один проект {project.name}, найдено {len(links)}")
        links[0].click()

        # Перед удалением убеждаемся, что открыли нужную карточку.
        field = self.wait.until(EC.visibility_of_element_located(self.name_field))
        if field.get_attribute("value") != project.name:
            raise AssertionError("Открыта карточка другого проекта")
        self.wait.until(EC.element_to_be_clickable(self.delete_button)).click()
        self.wait.until(EC.element_to_be_clickable(self.confirm_button)).click()
        self.wait_for_projects_page()
