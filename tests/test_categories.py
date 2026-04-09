class TestCreateCategory:
    def test_create_category(self, client):
        response = client.post(
            "/api/v1/categories/",
            json={
                "name": "Groceries",
                "description": "Weekly grocery shopping",
                "color": "#22C55E",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Groceries"
        assert data["color"] == "#22C55E"

    def test_create_category_default_color(self, client):
        response = client.post(
            "/api/v1/categories/",
            json={"name": "Misc"},
        )
        assert response.status_code == 201
        assert response.json()["color"] == "#6B7280"

    def test_create_category_invalid_color(self, client):
        response = client.post(
            "/api/v1/categories/",
            json={"name": "Bad", "color": "not-a-color"},
        )
        assert response.status_code == 422


class TestListCategories:
    def test_list_empty(self, client):
        response = client.get("/api/v1/categories/")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_categories(self, client):
        client.post("/api/v1/categories/", json={"name": "Alpha"})
        client.post("/api/v1/categories/", json={"name": "Beta"})
        response = client.get("/api/v1/categories/")
        data = response.json()
        assert len(data) == 2


class TestUpdateCategory:
    def test_update_name(self, client):
        create_resp = client.post(
            "/api/v1/categories/", json={"name": "Old Name"}
        )
        cat_id = create_resp.json()["id"]
        response = client.patch(
            f"/api/v1/categories/{cat_id}",
            json={"name": "New Name"},
        )
        assert response.status_code == 200
        assert response.json()["name"] == "New Name"

    def test_update_nonexistent(self, client):
        response = client.patch(
            "/api/v1/categories/9999", json={"name": "X"}
        )
        assert response.status_code == 404


class TestDeleteCategory:
    def test_delete_existing(self, client):
        create_resp = client.post(
            "/api/v1/categories/", json={"name": "Temp"}
        )
        cat_id = create_resp.json()["id"]
        response = client.delete(f"/api/v1/categories/{cat_id}")
        assert response.status_code == 204

    def test_delete_nonexistent(self, client):
        response = client.delete("/api/v1/categories/9999")
        assert response.status_code == 404
