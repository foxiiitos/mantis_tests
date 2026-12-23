

def test_add_project(app, new_project):
    old_projects = app.project.get_project_list()

    app.project.create(new_project)

    new_projects = app.project.get_project_list()
    assert len(new_projects) == len(old_projects) + 1

    old_projects.append(new_project)
    assert sorted(old_projects) == sorted(new_projects)