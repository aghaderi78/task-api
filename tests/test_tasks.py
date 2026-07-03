import pytest


@pytest.fixture()
def sample_task(client):
    response = client.post(
        "/tasks", json={"title": "خرید نان", "description": "قبل از ساعت ۸"}
    )
    return response.json()



def test_create_task(client):
    response = client.post("/tasks", json={"title": "یادگیری تست‌نویسی"})

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "یادگیری تست‌نویسی"
    assert data["is_done"] is False
    assert "id" in data


def test_read_task(client, sample_task):
    task_id = sample_task["id"]

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["title"] == "خرید نان"


def test_list_tasks(client, sample_task):
    client.post("/tasks", json={"title": "تسک دوم"})

    response = client.get("/tasks")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_update_task_partial(client, sample_task):
    task_id = sample_task["id"]

    response = client.patch(f"/tasks/{task_id}", json={"is_done": True})

    assert response.status_code == 200
    data = response.json()
    assert data["is_done"] is True
    assert data["title"] == "خرید نان"


def test_delete_task(client, sample_task):
    task_id = sample_task["id"]

    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204

    # حالا دیگه نباید پیدا بشه
    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 404



def test_read_nonexistent_task_returns_404(client):
    response = client.get("/tasks/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_create_task_without_title_fails_validation(client):
    response = client.post("/tasks", json={"description": "بدون عنوان"})

    assert response.status_code == 422


def test_create_task_with_empty_title_fails_validation(client):
    response = client.post("/tasks", json={"title": ""})

    assert response.status_code == 422


def test_update_nonexistent_task_returns_404(client):
    response = client.patch("/tasks/9999", json={"is_done": True})

    assert response.status_code == 404


def test_delete_nonexistent_task_returns_404(client):
    response = client.delete("/tasks/9999")

    assert response.status_code == 404
    
def test_pagination(client):
    titles = []
    for i in range(1, 6):
        response = client.post("/tasks", json={"title": f"task {i}"})
        titles.append(response.json()["title"])

    response = client.get("/tasks?skip=2&limit=2")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["title"] == "task 3"
    assert data[1]["title"] == "task 4"
    
def test_filter_by_is_done(client):
    t1 = client.post("/tasks", json={"title": "done task"}).json()
    t2 = client.post("/tasks", json={"title": "not done task"}).json()

    client.patch(f"/tasks/{t1['id']}", json={"is_done": True})

    response = client.get("/tasks?is_done=true")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "done task"