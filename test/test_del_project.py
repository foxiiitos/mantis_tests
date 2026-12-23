

def test_delete_project(app, existing_project):
    old_projects = app.project.get_project_list()

    app.project.delete(existing_project)

    new_projects = app.project.get_project_list()
    assert len(new_projects) == len(old_projects) - 1

    old_projects.remove(existing_project)
    assert sorted(old_projects) == sorted(new_projects)